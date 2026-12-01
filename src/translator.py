"""Преобразование учебного конфигурационного языка в XML."""

from xml.etree import ElementTree as xml

from .evaluator import evaluate_program
from .parser import parse


def append_value(parent, value):
    """Добавить один элемент XML и рекурсивно раскрыть массив."""
    if isinstance(value, list):
        element = xml.SubElement(parent, "list")
        for item in value:
            append_value(element, item)
    else:
        xml.SubElement(parent, "number").text = format(value, "f")


def translate(text):
    """Разобрать текст, вычислить значения и вернуть строку XML."""
    values = evaluate_program(parse(text))
    root = xml.Element("config")
    for value in values:
        append_value(root, value)
    xml.indent(root, space="  ")
    return xml.tostring(root, encoding="utf-8", xml_declaration=True).decode(
        "utf-8"
    )
