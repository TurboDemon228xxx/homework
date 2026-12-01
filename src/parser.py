"""Синтаксический разбор исходного текста средствами Lark."""

from lark import Lark, UnexpectedInput


PARSER = Lark.open(
    "grammar.lark", rel_to=__file__, parser="lalr",
    propagate_positions=True, maybe_placeholders=False,
)


class ConfigError(ValueError):
    """Ошибка исходного текста с позицией для пользователя."""


def parse(text):
    """Построить дерево программы или сообщить о синтаксической ошибке."""
    try:
        return PARSER.parse(text)
    except UnexpectedInput as exc:
        if getattr(exc, "token", None) is not None and exc.token.type == "$END":
            line = text.count("\n") + 1
            last_line = text.rsplit("\n", 1)[-1]
            column = len(last_line) + 1
            detail = "неожиданный конец файла"
            context = last_line + "\n" + " " * len(last_line.expandtabs()) + "^"
        else:
            line, column = exc.line, exc.column
            offset = exc.pos_in_stream
            detail = f"неожиданный символ {text[offset:offset + 1]!r}"
            if text.startswith("|#", offset):
                detail = "многострочный комментарий не закрыт"
            context = exc.get_context(text).rstrip()
        raise ConfigError(
            f"Строка {line}, столбец {column}: {detail}\n{context}"
        ) from None
