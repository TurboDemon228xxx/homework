"""Проверки вычислений, XML и интерфейса командной строки."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as xml

from src.__main__ import main
from src.parser import ConfigError
from src.translator import translate


class TranslatorTests(unittest.TestCase):
    """Разбирать выходной XML и проверять вычисленные значения."""

    def test_arithmetic_and_references(self):
        source = """
        let _base2 = 4.
        let multiplied = .[* _base2 3].
        list(.[+ multiplied 1]., .[- 2 5]., .[+ 0.1 0.2].)
        """
        root = xml.fromstring(translate(source))
        self.assertEqual(root.tag, "config")
        self.assertEqual([x.text for x in root.findall("list/number")],
                         ["13", "-3", "0.3"])

    def test_nested_arrays_and_length(self):
        source = """
        let values = list(12., list(3., 4.))
        list(list(), .[len values]., .[len() list(1., list(2.))].,
             .[* .[len list()]. .[+ 3 2].].)
        """
        root = xml.fromstring(translate(source))
        self.assertIsNotNone(root.find("list/list"))
        self.assertEqual([x.text for x in root.findall("list/number")],
                         ["2", "2", "0"])

    def test_declared_list_name_and_source_order(self):
        source = "let list = list(2.)\n.[len list].\n3.25"
        root = xml.fromstring(translate(source))
        numbers = [item.text for item in root.findall("number")]
        self.assertEqual(numbers, ["1", "3.25"])

    def test_empty_configuration(self):
        root = xml.fromstring(translate("; комментарий\nlet temporary = 1."))
        self.assertEqual(list(root), [])

    def test_long_decimal_is_not_rounded(self):
        source = ".[+ 123456789012345678901234567890. 0.1]."
        root = xml.fromstring(translate(source))
        self.assertEqual(root[0].text, "123456789012345678901234567890.1")

    def test_semantic_errors(self):
        cases = {
            ".[+ missing 1].": "неизвестная константа",
            "let a = .[+ b 1].\nlet b = 1.": "неизвестная константа",
            "let a = 1.\nlet a = 2.": "уже объявлена",
            ".[len 2].": "len ожидает массив",
            ".[* list() 2].": "ожидает два числа",
        }
        for source, message in cases.items():
            with self.subTest(source=source), self.assertRaisesRegex(
                ConfigError, f"Строка .*{message}"
            ):
                translate(source)


class CliTests(unittest.TestCase):
    """Проверить UTF-8, коды возврата и разные потоки вывода."""

    def run_input(self, content=None):
        """Вызвать main с временным файлом или отсутствующим путём."""
        stdout, stderr = io.StringIO(), io.StringIO()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "настройки.cfg"
            if content is not None:
                path.write_bytes(content)
            with contextlib.redirect_stdout(stdout):
                with contextlib.redirect_stderr(stderr):
                    code = main(["--input", str(path)])
        return code, stdout.getvalue(), stderr.getvalue()

    def test_std_output_contains_only_xml(self):
        code, stdout, stderr = self.run_input(b"\xef\xbb\xbf2.5")
        self.assertEqual((code, stderr), (0, ""))
        self.assertEqual(xml.fromstring(stdout)[0].text, "2.5")

    def test_bad_input_leaves_stdout_empty(self):
        for content in (b"list(", b"\xff", None):
            with self.subTest(content=content):
                code, stdout, stderr = self.run_input(content)
                self.assertEqual((code, stdout), (1, ""))
                self.assertIn("настройки.cfg", stderr)
