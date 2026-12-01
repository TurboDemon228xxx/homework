"""Проверки грамматики, комментариев и координат ошибок."""

import unittest

from src.parser import ConfigError, parse


class ParserTests(unittest.TestCase):
    """Проверить структуру дерева и отклонение неверной записи."""

    def test_comments_and_nested_arrays(self):
        source = "; заголовок\n|# строка\nещё строка #|\nlist(2., list(), 3.25)"
        tree = parse(source)
        self.assertEqual(len(list(tree.find_data("array"))), 2)
        self.assertEqual(len(list(tree.find_data("number"))), 2)

    def test_constant_names_and_prefix_nesting(self):
        source = "let _Total2 = 4.\nlet offset = 2.\n.[+ _Total2 .[* 2 3].]."
        tree = parse(source)
        self.assertEqual(len(list(tree.find_data("declaration"))), 2)
        self.assertEqual(len(list(tree.find_data("arithmetic"))), 2)

    def test_integer_in_expression_only(self):
        parse(".[+ 1 4.].")
        for source in ("1", "list(2)", "let x = 1", ".5", "-1.0"):
            with self.subTest(source=source), self.assertRaises(ConfigError):
                parse(source)

    def test_bad_constructs(self):
        cases = (
            "list(1. 2.)", "list(1.,)", "let 4x = 2.", "letx = 2.",
            ".[/ 1 2].", ".[+ 1].", ".[len 1 2].", ".[* 1 2]",
        )
        for source in cases:
            with self.subTest(source=source), self.assertRaises(ConfigError):
                parse(source)

    def test_error_locations(self):
        with self.assertRaisesRegex(ConfigError, "Строка 2, столбец 2"):
            parse("; комментарий\n @")
        with self.assertRaisesRegex(ConfigError, "комментарий не закрыт"):
            parse("1.\n|# незакрытый")
        with self.assertRaisesRegex(ConfigError, "Строка 2, столбец 1"):
            parse("list(\n")
