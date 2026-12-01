"""Точка входа транслятора варианта 26."""

import argparse
import sys
from decimal import DecimalException
from pathlib import Path

from .parser import ConfigError
from .translator import translate


def main(argv=None):
    """Принять путь к конфигурации и вывести XML в stdout."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-i", "--input", type=Path, required=True,
                        help="путь к файлу конфигурации в UTF-8")
    path = parser.parse_args(argv).input
    try:
        result = translate(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, ConfigError, DecimalException) as exc:
        print(f"{path}: {exc}", file=sys.stderr)
        return 1
    except RecursionError:
        print(f"{path}: превышена глубина вложенности", file=sys.stderr)
        return 1
    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
