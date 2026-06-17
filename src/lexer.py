"""
Lexer (Tokenizer)
=================
Turns raw source code string into a flat list of Token objects.
This is the very first stage — no understanding yet, just labelling characters.

Supported tokens:
  Numbers, Strings, Identifiers, Keywords, Operators, Punctuation
"""

from dataclasses import dataclass
from enum import Enum, auto


class TT(Enum):
    """Token Types."""
    # Literals
    NUMBER     = auto()
    STRING     = auto()
    BOOL       = auto()
    NULL       = auto()

    # Identifiers & Keywords
    IDENT      = auto()
    LET        = auto()
    FN         = auto()
    RETURN     = auto()
    IF         = auto()
    ELSE       = auto()
    WHILE      = auto()
    FOR        = auto()
    PRINT      = auto()
    AND        = auto()
    OR         = auto()
    NOT        = auto()

    # Operators
    PLUS       = auto()
    MINUS      = auto()
    STAR       = auto()
    SLASH      = auto()
    PERCENT    = auto()
    EQ         = auto()   # =
    EQEQ       = auto()   # ==
    BANG       = auto()   # !
    BANGEQ     = auto()   # !=
    LT         = auto()   # <
    LTEQ       = auto()   # <=
    GT         = auto()   # >
    GTEQ       = auto()   # >=

    # Punctuation
    LPAREN     = auto()
    RPAREN     = auto()
    LBRACE     = auto()
    RBRACE     = auto()
    LBRACKET   = auto()
    RBRACKET   = auto()
    COMMA      = auto()
    SEMICOLON  = auto()
    COLON      = auto()

    # Special
    EOF        = auto()


KEYWORDS = {
    "let":    TT.LET,
    "fn":     TT.FN,
    "return": TT.RETURN,
    "if":     TT.IF,
    "else":   TT.ELSE,
    "while":  TT.WHILE,
    "for":    TT.FOR,
    "print":  TT.PRINT,
    "true":   TT.BOOL,
    "false":  TT.BOOL,
    "null":   TT.NULL,
    "and":    TT.AND,
    "or":     TT.OR,
    "not":    TT.NOT,
}


@dataclass
class Token:
    type:   TT
    value:  object   # raw value (number, string, identifier name…)
    line:   int
    col:    int

    def __repr__(self):
        return f"Token({self.type.name}, {self.value!r}, line={self.line})"


class LexerError(Exception):
    pass


class Lexer:
    """
    Walks the source string character-by-character.
    Emits a Token every time it recognises a complete lexeme.

    Key idea: peek at the current char, decide which token type
    it starts, then consume chars until the token is complete.
    """

    def __init__(self, source: str):
        self.source = source
        self.pos    = 0
        self.line   = 1
        self.col    = 1
        self.tokens = []

    # ── Helpers ──────────────────────────────────────────────

    def peek(self, offset: int = 0) -> str:
        idx = self.pos + offset
        return self.source[idx] if idx < len(self.source) else "\0"

    def advance(self) -> str:
        ch = self.source[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def match(self, expected: str) -> bool:
        if self.pos < len(self.source) and self.source[self.pos] == expected:
            self.advance()
            return True
        return False

    def add(self, tt: TT, value=None):
        self.tokens.append(Token(tt, value, self.line, self.col))

    def error(self, msg):
        raise LexerError(f"[line {self.line}:{self.col}] Lexer error: {msg}")

    # ── Main scan loop ────────────────────────────────────────

    def tokenize(self) -> list[Token]:
        while self.pos < len(self.source):
            self._scan_token()
        self.tokens.append(Token(TT.EOF, None, self.line, self.col))
        return self.tokens

    def _scan_token(self):
        ch = self.advance()
        col = self.col

        # Skip whitespace
        if ch in " \t\r\n":
            return

        # Skip comments  # ...
        if ch == "#":
            while self.pos < len(self.source) and self.peek() != "\n":
                self.advance()
            return

        # Single-char tokens
        single = {
            "(": TT.LPAREN, ")": TT.RPAREN,
            "{": TT.LBRACE, "}": TT.RBRACE,
            "[": TT.LBRACKET, "]": TT.RBRACKET,
            ",": TT.COMMA,
            ";": TT.SEMICOLON,
            ":": TT.COLON,
            "+": TT.PLUS,
            "-": TT.MINUS,
            "*": TT.STAR,
            "/": TT.SLASH,
            "%": TT.PERCENT,
        }
        if ch in single:
            self.add(single[ch], ch)
            return

        # One-or-two char tokens
        if ch == "=":
            self.add(TT.EQEQ if self.match("=") else TT.EQ, "==" if self.peek(-1) == "=" else "=")
            return
        if ch == "!":
            self.add(TT.BANGEQ if self.match("=") else TT.BANG, "!=" if self.peek(-1) == "=" else "!")
            return
        if ch == "<":
            self.add(TT.LTEQ if self.match("=") else TT.LT)
            return
        if ch == ">":
            self.add(TT.GTEQ if self.match("=") else TT.GT)
            return

        # String literals
        if ch == '"':
            self._string()
            return

        # Number literals
        if ch.isdigit():
            self._number(ch)
            return

        # Identifiers & keywords
        if ch.isalpha() or ch == "_":
            self._identifier(ch)
            return

        self.error(f"Unexpected character: {ch!r}")

    def _string(self):
        start = self.pos
        chars = []
        while self.pos < len(self.source) and self.peek() != '"':
            c = self.advance()
            if c == "\\":                        # escape sequences
                esc = self.advance()
                chars.append({"n": "\n", "t": "\t", "\\": "\\", '"': '"'}.get(esc, esc))
            else:
                chars.append(c)
        if self.pos >= len(self.source):
            self.error("Unterminated string")
        self.advance()  # closing "
        self.add(TT.STRING, "".join(chars))

    def _number(self, first: str):
        digits = [first]
        while self.peek().isdigit():
            digits.append(self.advance())
        if self.peek() == "." and self.peek(1).isdigit():
            digits.append(self.advance())  # '.'
            while self.peek().isdigit():
                digits.append(self.advance())
            self.add(TT.NUMBER, float("".join(digits)))
        else:
            self.add(TT.NUMBER, int("".join(digits)))

    def _identifier(self, first: str):
        chars = [first]
        while self.peek().isalnum() or self.peek() == "_":
            chars.append(self.advance())
        name = "".join(chars)
        tt = KEYWORDS.get(name, TT.IDENT)
        # Resolve bool/null values
        if tt == TT.BOOL:
            self.add(tt, name == "true")
        elif tt == TT.NULL:
            self.add(tt, None)
        else:
            self.add(tt, name)
