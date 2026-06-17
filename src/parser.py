"""
Recursive-Descent Parser
========================
Turns a flat list of Tokens into a tree of AST nodes.

Each grammar rule becomes a method.
The call stack IS the parse tree while parsing.

Grammar (simplified):
  program     → stmt*
  stmt        → let | fn | return | if | while | for | print | expr_stmt
  expr        → assign
  assign      → ident = expr  |  or_expr
  or_expr     → and_expr (or and_expr)*
  and_expr    → equality (and equality)*
  equality    → comparison ((==|!=) comparison)*
  comparison  → term ((<|<=|>|>=) term)*
  term        → factor ((+|-) factor)*
  factor      → unary ((*|/|%) unary)*
  unary       → not unary | - unary | call
  call        → primary ( "(" args ")" | "[" index "]" )*
  primary     → NUMBER | STRING | BOOL | NULL | IDENT | "(" expr ")" | "[" list "]"
"""

from .lexer import Token, TT
from .ast_nodes import *


class ParseError(Exception):
    pass


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos    = 0

    # ── Helpers ──────────────────────────────────────────────

    def peek(self) -> Token:
        return self.tokens[self.pos]

    def prev(self) -> Token:
        return self.tokens[self.pos - 1]

    def at_end(self) -> bool:
        return self.peek().type == TT.EOF

    def check(self, *types) -> bool:
        return self.peek().type in types

    def advance(self) -> Token:
        if not self.at_end():
            self.pos += 1
        return self.prev()

    def match(self, *types) -> bool:
        if self.check(*types):
            self.advance()
            return True
        return False

    def expect(self, tt: TT, msg: str) -> Token:
        if self.check(tt):
            return self.advance()
        tok = self.peek()
        raise ParseError(f"[line {tok.line}] Parse error at {tok.value!r}: {msg}")

    def error(self, msg: str):
        tok = self.peek()
        raise ParseError(f"[line {tok.line}] {msg}")

    # ── Entry ─────────────────────────────────────────────────

    def parse(self) -> Program:
        stmts = []
        while not self.at_end():
            stmts.append(self._stmt())
        return Program(stmts)

    # ── Statements ────────────────────────────────────────────

    def _stmt(self):
        if self.match(TT.LET):    return self._let()
        if self.match(TT.FN):     return self._fn()
        if self.match(TT.RETURN): return self._return()
        if self.match(TT.IF):     return self._if()
        if self.match(TT.WHILE):  return self._while()
        if self.match(TT.FOR):    return self._for()
        if self.match(TT.PRINT):  return self._print()
        if self.check(TT.LBRACE): return self._block()
        return self._expr_stmt()

    def _let(self):
        name = self.expect(TT.IDENT, "Expected variable name after 'let'").value
        self.expect(TT.EQ, "Expected '=' after variable name")
        value = self._expr()
        self.match(TT.SEMICOLON)
        return LetStmt(name, value)

    def _fn(self):
        name = self.expect(TT.IDENT, "Expected function name").value
        self.expect(TT.LPAREN, "Expected '(' after function name")
        params = []
        if not self.check(TT.RPAREN):
            params.append(self.expect(TT.IDENT, "Expected parameter name").value)
            while self.match(TT.COMMA):
                params.append(self.expect(TT.IDENT, "Expected parameter name").value)
        self.expect(TT.RPAREN, "Expected ')' after parameters")
        body = self._block()
        return FnDecl(name, params, body)

    def _return(self):
        value = None
        if not self.check(TT.SEMICOLON) and not self.check(TT.RBRACE):
            value = self._expr()
        self.match(TT.SEMICOLON)
        return ReturnStmt(value)

    def _if(self):
        self.expect(TT.LPAREN, "Expected '(' after 'if'")
        cond = self._expr()
        self.expect(TT.RPAREN, "Expected ')' after condition")
        then = self._block()
        else_ = None
        if self.match(TT.ELSE):
            if self.check(TT.IF):
                self.advance()
                else_ = self._if()
            else:
                else_ = self._block()
        return IfStmt(cond, then, else_)

    def _while(self):
        self.expect(TT.LPAREN, "Expected '(' after 'while'")
        cond = self._expr()
        self.expect(TT.RPAREN, "Expected ')'")
        body = self._block()
        return WhileStmt(cond, body)

    def _for(self):
        self.expect(TT.LPAREN, "Expected '(' after 'for'")
        init = self._stmt()
        cond = self._expr(); self.expect(TT.SEMICOLON, "Expected ';'")
        step = self._expr()
        self.expect(TT.RPAREN, "Expected ')'")
        body = self._block()
        return ForStmt(init, cond, step, body)

    def _print(self):
        self.expect(TT.LPAREN, "Expected '(' after 'print'")
        value = self._expr()
        self.expect(TT.RPAREN, "Expected ')'")
        self.match(TT.SEMICOLON)
        return PrintStmt(value)

    def _block(self):
        self.expect(TT.LBRACE, "Expected '{'")
        stmts = []
        while not self.check(TT.RBRACE) and not self.at_end():
            stmts.append(self._stmt())
        self.expect(TT.RBRACE, "Expected '}'")
        return Block(stmts)

    def _expr_stmt(self):
        expr = self._expr()
        self.match(TT.SEMICOLON)
        return ExprStmt(expr)

    # ── Expressions (precedence climbing) ────────────────────

    def _expr(self):
        return self._assign()

    def _assign(self):
        expr = self._or()
        if self.check(TT.EQ):
            if isinstance(expr, Identifier):
                self.advance()
                value = self._assign()
                return Assign(expr.name, value)
            elif isinstance(expr, Index):
                pass  # handled in interpreter as a special case
        return expr

    def _or(self):
        left = self._and()
        while self.match(TT.OR):
            right = self._and()
            left = BinOp("or", left, right)
        return left

    def _and(self):
        left = self._equality()
        while self.match(TT.AND):
            right = self._equality()
            left = BinOp("and", left, right)
        return left

    def _equality(self):
        left = self._comparison()
        while self.check(TT.EQEQ, TT.BANGEQ):
            op = self.advance().value
            right = self._comparison()
            left = BinOp(op, left, right)
        return left

    def _comparison(self):
        left = self._term()
        while self.check(TT.LT, TT.LTEQ, TT.GT, TT.GTEQ):
            op = self.advance()
            # map TT to string operator
            op_str = {TT.LT: "<", TT.LTEQ: "<=", TT.GT: ">", TT.GTEQ: ">="}.get(op.type, op.value)
            right = self._term()
            left = BinOp(op_str, left, right)
        return left

    def _term(self):
        left = self._factor()
        while self.check(TT.PLUS, TT.MINUS):
            op = self.advance().value
            right = self._factor()
            left = BinOp(op, left, right)
        return left

    def _factor(self):
        left = self._unary()
        while self.check(TT.STAR, TT.SLASH, TT.PERCENT):
            op = self.advance().value
            right = self._unary()
            left = BinOp(op, left, right)
        return left

    def _unary(self):
        if self.match(TT.MINUS):
            return UnaryOp("-", self._unary())
        if self.match(TT.NOT, TT.BANG):
            return UnaryOp("not", self._unary())
        return self._call()

    def _call(self):
        expr = self._primary()
        while True:
            if self.match(TT.LPAREN):
                args = []
                if not self.check(TT.RPAREN):
                    args.append(self._expr())
                    while self.match(TT.COMMA):
                        args.append(self._expr())
                self.expect(TT.RPAREN, "Expected ')' after arguments")
                expr = Call(expr, args)
            elif self.match(TT.LBRACKET):
                idx = self._expr()
                self.expect(TT.RBRACKET, "Expected ']'")
                expr = Index(expr, idx)
            else:
                break
        return expr

    def _primary(self):
        if self.match(TT.NUMBER): return NumberLiteral(self.prev().value)
        if self.match(TT.STRING): return StringLiteral(self.prev().value)
        if self.match(TT.BOOL):   return BoolLiteral(self.prev().value)
        if self.match(TT.NULL):   return NullLiteral()
        if self.match(TT.IDENT):  return Identifier(self.prev().value)

        if self.match(TT.LBRACKET):
            elements = []
            if not self.check(TT.RBRACKET):
                elements.append(self._expr())
                while self.match(TT.COMMA):
                    elements.append(self._expr())
            self.expect(TT.RBRACKET, "Expected ']'")
            return ListLiteral(elements)

        if self.match(TT.LPAREN):
            expr = self._expr()
            self.expect(TT.RPAREN, "Expected ')'")
            return expr

        self.error(f"Unexpected token: {self.peek()!r}")
