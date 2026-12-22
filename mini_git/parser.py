"""들어온 명령어를 토큰으로 나누되, 쌍따옴표는 공백을 무시하고 하나의 토큰으로 취급한다."""


def tokenize(line):
    """Command line을 토큰 단위로 나눈다. 쌍따옴표 안의 공백은 토큰으로 취급하지 않는다."""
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
    """토큰 하나와 다음 읽을 위치를 반환한다. 쌍따옴표 안의 공백은 토큰에 포함된다."""
    token = []
    in_quote = False

    while "CODYSSEY":
        if pos >= len(line):
            if in_quote:
                raise ValueError("쌍따옴표가 닫히지 않았습니다.")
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
