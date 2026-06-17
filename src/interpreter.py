"""
Tree-Walking Interpreter
========================
Walks the AST and executes each node directly.
No bytecode, no compilation — just recursive Python calls.

Key concepts:
  Environment  — a dictionary of variable name → value, chained for scopes
  ReturnSignal — a Python exception used to unwind the call stack on 'return'
  Function     — a first-class value storing params + body + closure env
"""

from .ast_nodes import *


# ── Exceptions used for control flow ─────────────────────────

class ReturnSignal(Exception):
    """Raised by 'return' to unwind the call stack back to the function call site."""
    def __init__(self, value):
        self.value = value

class RuntimeError_(Exception):
    pass


# ── Environment (variable scope) ─────────────────────────────

class Environment:
    """
    A linked-list of scopes.
    Each function call or block creates a new Environment
    that points to its parent. Variable lookup walks up the chain.

    outer=None means global scope.
    """

    def __init__(self, outer=None):
        self.vars  = {}
        self.outer = outer

    def get(self, name: str):
        if name in self.vars:
            return self.vars[name]
        if self.outer:
            return self.outer.get(name)
        raise RuntimeError_(f"Undefined variable: '{name}'")

    def set(self, name: str, value):
        """Create or update in the innermost scope that owns name (or current)."""
        if name in self.vars:
            self.vars[name] = value
            return
        if self.outer and self.outer._has(name):
            self.outer.set(name, value)
            return
        self.vars[name] = value  # new variable in current scope

    def define(self, name: str, value):
        """Always define in current scope (used by 'let' and parameters)."""
        self.vars[name] = value

    def _has(self, name: str) -> bool:
        if name in self.vars:
            return True
        return self.outer._has(name) if self.outer else False


# ── First-class Function ──────────────────────────────────────

class LangFunction:
    """
    A user-defined function.
    Stores params, body AST, and the closure environment
    (the env where the fn was defined, so it can close over variables).
    """

    def __init__(self, name, params, body, closure: Environment):
        self.name    = name
        self.params  = params
        self.body    = body
        self.closure = closure

    def __repr__(self):
        return f"<fn {self.name}({', '.join(self.params)})>"


# ── Built-in functions ────────────────────────────────────────

def _builtin_len(args):
    if len(args) != 1: raise RuntimeError_("len() takes 1 argument")
    v = args[0]
    if isinstance(v, (str, list)): return len(v)
    raise RuntimeError_(f"len() not supported for {type(v).__name__}")

def _builtin_type(args):
    if len(args) != 1: raise RuntimeError_("type() takes 1 argument")
    v = args[0]
    mapping = {int: "number", float: "number", str: "string",
               bool: "bool", list: "list", type(None): "null",
               LangFunction: "function"}
    return mapping.get(type(v), "unknown")

def _builtin_str(args):
    if len(args) != 1: raise RuntimeError_("str() takes 1 argument")
    return _display(args[0])

def _builtin_num(args):
    if len(args) != 1: raise RuntimeError_("num() takes 1 argument")
    try: return int(args[0]) if isinstance(args[0], str) and "." not in args[0] else float(args[0])
    except: raise RuntimeError_(f"Cannot convert {args[0]!r} to number")

def _builtin_append(args):
    if len(args) != 2: raise RuntimeError_("append() takes 2 arguments")
    if not isinstance(args[0], list): raise RuntimeError_("append() first arg must be a list")
    args[0].append(args[1])
    return args[0]

def _builtin_range(args):
    if len(args) == 1: return list(range(int(args[0])))
    if len(args) == 2: return list(range(int(args[0]), int(args[1])))
    raise RuntimeError_("range() takes 1 or 2 arguments")

BUILTINS = {
    "len":    _builtin_len,
    "type":   _builtin_type,
    "str":    _builtin_str,
    "num":    _builtin_num,
    "append": _builtin_append,
    "range":  _builtin_range,
}


def _display(value) -> str:
    """Convert a runtime value to its display string."""
    if value is None:    return "null"
    if value is True:    return "true"
    if value is False:   return "false"
    if isinstance(value, list):
        return "[" + ", ".join(_display(v) for v in value) + "]"
    if isinstance(value, float) and value == int(value):
        return str(int(value))
    return str(value)


# ── Interpreter ───────────────────────────────────────────────

class Interpreter:
    """
    Walks the AST recursively.
    exec_*  methods handle statements (side effects).
    eval_*  methods handle expressions (return a value).
    """

    def __init__(self, output_fn=None):
        self.globals = Environment()
        self.output  = output_fn or print   # injectable for testing
        self._setup_builtins()

    def _setup_builtins(self):
        for name, fn in BUILTINS.items():
            self.globals.define(name, fn)

    # ── Top-level entry ───────────────────────────────────────

    def run(self, program: Program, env: Environment = None):
        env = env or self.globals
        result = None
        for stmt in program.stmts:
            result = self._exec(stmt, env)
        return result

    # ── Statement dispatch ────────────────────────────────────

    def _exec(self, node, env: Environment):
        name = type(node).__name__
        method = getattr(self, f"_exec_{name}", None)
        if method is None:
            raise RuntimeError_(f"Unknown statement node: {name}")
        return method(node, env)

    def _exec_LetStmt(self, node: LetStmt, env: Environment):
        value = self._eval(node.value, env)
        env.define(node.name, value)

    def _exec_PrintStmt(self, node: PrintStmt, env: Environment):
        value = self._eval(node.value, env)
        self.output(_display(value))

    def _exec_ExprStmt(self, node: ExprStmt, env: Environment):
        return self._eval(node.expr, env)

    def _exec_Block(self, node: Block, env: Environment):
        block_env = Environment(outer=env)   # new scope
        result = None
        for stmt in node.stmts:
            result = self._exec(stmt, block_env)
        return result

    def _exec_IfStmt(self, node: IfStmt, env: Environment):
        cond = self._eval(node.cond, env)
        if self._truthy(cond):
            self._exec(node.then, env)
        elif node.else_:
            self._exec(node.else_, env)

    def _exec_WhileStmt(self, node: WhileStmt, env: Environment):
        while self._truthy(self._eval(node.cond, env)):
            self._exec(node.body, env)

    def _exec_ForStmt(self, node: ForStmt, env: Environment):
        loop_env = Environment(outer=env)
        self._exec(node.init, loop_env)
        while self._truthy(self._eval(node.cond, loop_env)):
            self._exec(node.body, loop_env)
            self._eval(node.step, loop_env)

    def _exec_FnDecl(self, node: FnDecl, env: Environment):
        fn = LangFunction(node.name, node.params, node.body, env)
        env.define(node.name, fn)

    def _exec_ReturnStmt(self, node: ReturnStmt, env: Environment):
        value = self._eval(node.value, env) if node.value is not None else None
        raise ReturnSignal(value)

    def _exec_Program(self, node: Program, env: Environment):
        return self.run(node, env)

    # ── Expression dispatch ───────────────────────────────────

    def _eval(self, node, env: Environment):
        name = type(node).__name__
        method = getattr(self, f"_eval_{name}", None)
        if method is None:
            raise RuntimeError_(f"Unknown expression node: {name}")
        return method(node, env)

    def _eval_NumberLiteral(self, node, env): return node.value
    def _eval_StringLiteral(self, node, env): return node.value
    def _eval_BoolLiteral(self, node, env):   return node.value
    def _eval_NullLiteral(self, node, env):   return None

    def _eval_ListLiteral(self, node: ListLiteral, env):
        return [self._eval(e, env) for e in node.elements]

    def _eval_Identifier(self, node: Identifier, env):
        return env.get(node.name)

    def _eval_Assign(self, node: Assign, env: Environment):
        value = self._eval(node.value, env)
        env.set(node.name, value)
        return value

    def _eval_BinOp(self, node: BinOp, env: Environment):
        # Short-circuit logic
        if node.op == "and":
            left = self._eval(node.left, env)
            return left if not self._truthy(left) else self._eval(node.right, env)
        if node.op == "or":
            left = self._eval(node.left, env)
            return left if self._truthy(left) else self._eval(node.right, env)

        left  = self._eval(node.left, env)
        right = self._eval(node.right, env)
        op    = node.op

        if op == "+":
            if isinstance(left, (int, float)) and isinstance(right, (int, float)):
                return left + right
            return _display(left) + _display(right)  # string concat
        if op == "-":  return left - right
        if op == "*":  return left * right
        if op == "/":
            if right == 0: raise RuntimeError_("Division by zero")
            result = left / right
            return int(result) if result == int(result) else result
        if op == "%":  return left % right
        if op == "==": return left == right
        if op == "!=": return left != right
        if op == "<":  return left < right
        if op == "<=": return left <= right
        if op == ">":  return left > right
        if op == ">=": return left >= right
        raise RuntimeError_(f"Unknown operator: {op}")

    def _eval_UnaryOp(self, node: UnaryOp, env: Environment):
        val = self._eval(node.operand, env)
        if node.op == "-":   return -val
        if node.op == "not": return not self._truthy(val)
        raise RuntimeError_(f"Unknown unary op: {node.op}")

    def _eval_Call(self, node: Call, env: Environment):
        callee = self._eval(node.callee, env)
        args   = [self._eval(a, env) for a in node.args]

        # Built-in (Python callable)
        if callable(callee) and not isinstance(callee, LangFunction):
            return callee(args)

        # User-defined function
        if isinstance(callee, LangFunction):
            if len(args) != len(callee.params):
                raise RuntimeError_(
                    f"'{callee.name}' expects {len(callee.params)} args, got {len(args)}"
                )
            # Create new scope, bind params
            call_env = Environment(outer=callee.closure)
            for param, arg in zip(callee.params, args):
                call_env.define(param, arg)
            # Execute body, catch return
            try:
                self._exec(callee.body, call_env)
                return None
            except ReturnSignal as r:
                return r.value

        raise RuntimeError_(f"'{_display(callee)}' is not callable")

    def _eval_Index(self, node: Index, env: Environment):
        obj = self._eval(node.obj, env)
        idx = self._eval(node.index, env)
        if isinstance(obj, (list, str)):
            try:
                return obj[int(idx)]
            except IndexError:
                raise RuntimeError_(f"Index {idx} out of bounds (len={len(obj)})")
        raise RuntimeError_(f"Cannot index into {type(obj).__name__}")

    # ── Helpers ───────────────────────────────────────────────

    def _truthy(self, value) -> bool:
        """Everything is truthy except false, null, 0, and empty string/list."""
        if value is None:           return False
        if value is False:          return False
        if isinstance(value, (int, float)) and value == 0: return False
        if isinstance(value, (str, list)) and len(value) == 0: return False
        return True
