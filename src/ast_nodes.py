"""
AST Nodes
=========
Every grammatical construct in the language maps to one of these dataclasses.
The parser builds a tree of these; the interpreter walks it.

Expressions  → produce a value
Statements   → produce a side effect (assignment, print, if, while, …)
"""

from dataclasses import dataclass, field
from typing import Any, Optional


# ─────────────────────────────────────────────────────────────
# Expressions  (evaluate to a value)
# ─────────────────────────────────────────────────────────────

@dataclass
class NumberLiteral:
    value: float | int

@dataclass
class StringLiteral:
    value: str

@dataclass
class BoolLiteral:
    value: bool

@dataclass
class NullLiteral:
    pass

@dataclass
class ListLiteral:
    elements: list   # list of expressions

@dataclass
class Identifier:
    name: str

@dataclass
class BinOp:
    """Binary operation: left OP right  (e.g.  a + b,  x == y)"""
    op:    str
    left:  Any
    right: Any

@dataclass
class UnaryOp:
    """Unary operation: OP operand  (e.g.  -x,  not flag)"""
    op:      str
    operand: Any

@dataclass
class Assign:
    """Variable assignment: name = expr"""
    name:  str
    value: Any

@dataclass
class Call:
    """Function call: callee(args...)"""
    callee: Any        # usually an Identifier, but can be any expr
    args:   list

@dataclass
class Index:
    """List/string indexing: obj[index]"""
    obj:   Any
    index: Any


# ─────────────────────────────────────────────────────────────
# Statements  (execute for side effects)
# ─────────────────────────────────────────────────────────────

@dataclass
class LetStmt:
    """Variable declaration: let name = expr"""
    name:  str
    value: Any

@dataclass
class PrintStmt:
    """print expr"""
    value: Any

@dataclass
class ExprStmt:
    """A bare expression used as a statement (e.g. a function call)."""
    expr: Any

@dataclass
class Block:
    """{ stmt; stmt; … }"""
    stmts: list

@dataclass
class IfStmt:
    """if (cond) { then } else { else_ }"""
    cond:  Any
    then:  Any
    else_: Optional[Any] = None

@dataclass
class WhileStmt:
    """while (cond) { body }"""
    cond: Any
    body: Any

@dataclass
class ForStmt:
    """for (init; cond; step) { body }"""
    init: Any
    cond: Any
    step: Any
    body: Any

@dataclass
class FnDecl:
    """fn name(params) { body }"""
    name:   str
    params: list
    body:   Any

@dataclass
class ReturnStmt:
    """return expr"""
    value: Optional[Any] = None

@dataclass
class Program:
    """Root node — list of top-level statements."""
    stmts: list
