import re
from typing import NamedTuple


class Token(NamedTuple):
    type: str
    value: str
    line: int
    column: int


def tokenize(code: str):
    tokenSpecification = [
        # assignments
        ('TOOL_TYPE', r'\b(?:pen|pencil|marker|brush|crayon)\b'),
        ('USER_TYPE', r'\bpaper\b'),

        # keyword
        ('SIZE', r'\bsize\b'),

        # input and output
        ('INPUT', r'\binput\b'),
        ('OUTPUT', r'\bshow\b'),

        # conditional
        ('IF', r'\bif\b'),
        ('THEN', r'\bthen\b'),
        ('ELSE', r'\belse\b'),
        ('END', r'\bend\b'),

        # loops
        ('FOR', r'\bfor\b'),
        ('TIMES', r'\btimes\b'),
        ('DRAW', r'\bdraw\b'),
        ('FILL', r'\bfill\b'),
        ('STOP', r'\bstop\b'),

        # operation on user type
        ('STROKE', r'\bstroke\b'),
        ('ON', r'\bon\b'),

        # operators
        ('OPERATOR', r'\b(?:bigger_equal|smaller_equal|not_equal|bigger|smaller|equal)\b'),

        # separator
        ('SEPARATOR', r';'),

        # others
        ('NEWLINE', r'\n'),
        ('SKIP', r'[ \t\r]+'),
        ('OTHER', r'\b[a-zA-Z0-9_]+\b|.')
    ]

    tokens = []

    # joins the patterns with '|' to be easier to process
    tok_regex = '|'.join('(?P<%s>%s)' % pair for pair in tokenSpecification)

    line_num = 1
    line_start = 0

    # we iterate through matched objects and return all tokens
    for mo in re.finditer(tok_regex, code):
        kind = mo.lastgroup                 # gives the type
        value = mo.group()                  # gives the value of the type
        column = mo.start() - line_start    # gives the column

        if kind == 'NEWLINE':
            line_start = mo.end()
            line_num += 1
        elif kind != 'SKIP':
            tokens.append(Token(kind, value, line_num, column))

    return tokens

