import re

from query_builder import QueryBuilder


_TOKEN = re.compile(r"\s*(>=|<|=|[+-]?[0-9]+(?![A-Za-z_0-9])|[A-Za-z_][A-Za-z_0-9]*)")
_INTEGER = re.compile(r"[+-]?[0-9]+")
_TEAM = re.compile(r"[A-Za-z][A-Za-z0-9]*")
_NUMERIC_FIELDS = ("goals", "assists", "points")


def _tokenize(query):
    query = query.strip()
    tokens = []
    position = 0
    while position < len(query):
        match = _TOKEN.match(query, position)
        if match is None:
            raise ValueError(f"Invalid character at position {position}")
        tokens.append(match.group(1))
        position = match.end()
    return tokens


def _parse_atom(tokens, position, builder):
    if len(tokens) - position < 3:
        raise ValueError("Expected a complete condition")
    field, operator, value = tokens[position:position + 3]
    if field == "team":
        if operator != "=" or not _TEAM.fullmatch(value) or value in ("and", "or", "not"):
            raise ValueError("Expected team = followed by a team name")
        return builder.plays_in(value), position + 3
    if field not in _NUMERIC_FIELDS:
        raise ValueError(f"Unknown field: {field}")
    if operator not in (">=", "<") or not _INTEGER.fullmatch(value):
        raise ValueError(f"Expected {field} >= or < followed by an integer")
    if operator == ">=":
        return builder.has_at_least(int(value), field), position + 3
    return builder.has_fewer_than(int(value), field), position + 3


def _parse_condition(tokens, position, builder):
    if position < len(tokens) and tokens[position] == "not":
        condition, position = _parse_atom(tokens, position + 1, QueryBuilder())
        return builder.not_(condition), position
    return _parse_atom(tokens, position, builder)


def _parse_and(tokens, position):
    builder, position = _parse_condition(tokens, position, QueryBuilder())
    while position < len(tokens) and tokens[position] == "and":
        builder, position = _parse_condition(tokens, position + 1, builder)
    return builder, position


def parse(query):
    tokens = _tokenize(query)
    builder, position = _parse_and(tokens, 0)
    alternatives = [builder]
    while position < len(tokens) and tokens[position] == "or":
        builder, position = _parse_and(tokens, position + 1)
        alternatives.append(builder)
    if position != len(tokens):
        raise ValueError(f"Unexpected token: {tokens[position]}")
    if len(alternatives) == 1:
        return alternatives[0].build()
    return QueryBuilder().one_of(*alternatives).build()
