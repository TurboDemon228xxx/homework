"""Вычисление констант и значений по дереву разбора."""

from decimal import Decimal, localcontext
from operator import add, mul, sub

from .parser import ConfigError


OPERATIONS = {"+": add, "-": sub, "*": mul}


def fail(message, position):
    """Добавить координаты к сообщению об ошибке вычисления."""
    raise ConfigError(f"Строка {position.line}, столбец {position.column}: "
                      f"{message}")


def calculate(operation, left, right):
    """Выполнить арифметику Decimal с запасом точности для двух чисел."""
    left_digits = left.as_tuple()
    right_digits = right.as_tuple()
    scale_gap = abs(left_digits.exponent - right_digits.exponent)
    with localcontext() as context:
        context.prec = len(left_digits.digits) + len(right_digits.digits)
        context.prec += scale_gap + 1
        return OPERATIONS[operation](left, right)


def evaluate_arithmetic(children, constants):
    """Посчитать оба аргумента и применить числовую операцию."""
    operation, left, right = children
    left = evaluate(left, constants)
    right = evaluate(right, constants)
    if isinstance(left, list) or isinstance(right, list):
        fail(f"операция {operation} ожидает два числа", operation)
    return calculate(operation, left, right)


def evaluate(node, constants):
    """Получить число или массив с вычисленными элементами."""
    kind = node.data
    children = node.children
    if kind == "number":
        return Decimal(children[0])
    if kind == "array":
        return [evaluate(item, constants) for item in children[1:]]
    if kind == "reference":
        token = children[0]
        name = str(token)
        if name not in constants:
            fail(f"неизвестная константа {name!r}", token)
        return constants[name]
    if kind == "length":
        value = evaluate(children[0], constants)
        if not isinstance(value, list):
            fail("len ожидает массив", node.meta)
        return Decimal(len(value))
    return evaluate_arithmetic(children, constants)


def evaluate_program(tree):
    """Обработать объявления по порядку и вернуть значения для вывода."""
    constants = {}
    values = []
    for statement in tree.children:
        if statement.data == "declaration":
            token, value = statement.children
            name = str(token)
            if name in constants:
                fail(f"константа {name!r} уже объявлена", token)
            constants[name] = evaluate(value, constants)
        else:
            values.append(evaluate(statement, constants))
    return values
