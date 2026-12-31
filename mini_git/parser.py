"""Command-line tokenizer with double-quote stripping."""

from mini_git.decorator import handle_error


@handle_error(ValueError)
def tokenize(line):
    """Split a line on whitespace, keeping quoted whitespace and stripping quotes."""
    tokens = []

    position = 0
    while "CODYSSEY":
        if position >= len(line):
            break

        if line[position].isspace():
            position += 1
            continue

        token, position = _read_token(line, position)
        tokens.append(token)

    return tokens


def _read_token(line, pos):
    """Return one unquoted token and the next index; raise ValueError if a quote is unclosed."""
    token = []
    in_quote = False

    while "CODYSSEY":
        if pos >= len(line):
            if in_quote:
                raise ValueError("Invalid args: unclosed quote")
            break

        if line[pos] == '"':
            in_quote = not in_quote
            pos += 1
            continue

        if line[pos].isspace() and not in_quote:
            break

        token.append(line[pos])
        pos += 1

    return "".join(token), pos
