"""Проверка двух полных конфигураций из разных областей."""

import unittest
from pathlib import Path
from xml.etree import ElementTree as xml

from src.translator import translate


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class ExampleTests(unittest.TestCase):
    """Проверить итоговые значения в XML примеров."""

    def example(self, filename):
        """Прочитать файл примера и разобрать его итоговый XML."""
        text = (EXAMPLES / filename).read_text(encoding="utf-8")
        return xml.fromstring(translate(text))

    def test_greenhouse(self):
        root = self.example("greenhouse.cfg")
        thresholds, irrigation, sensor_count = root.find("list")
        self.assertEqual([x.text for x in thresholds], ["18.0", "24.0"])
        self.assertEqual([x.text for x in irrigation], ["7.5", "19"])
        self.assertEqual(sensor_count.text, "3")

    def test_workout(self):
        root = self.example("workout.cfg")
        warmup_and_cooldown, duration = root.find("list")
        self.assertEqual([x.text for x in warmup_and_cooldown], ["120", "60"])
        self.assertEqual(duration.text, "160")
