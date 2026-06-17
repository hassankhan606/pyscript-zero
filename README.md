# syntax-from-scratch

> A toy programming language built from zero — lexer, recursive-descent parser, and tree-walking interpreter. Variables, loops, functions, recursion, closures, and lists. No libraries. Just Python.

---

## Quick Start

```bash
python demo.py              # see the language in action
python main.py              # interactive REPL
python main.py examples/programs.tl   # run a file
python main.py -c "print(1 + 2)"      # one-liner
python tests/test_lang.py             # run tests
```

No pip installs needed. Pure Python 3.10+.

---

## The Language

```
# Variables
let x = 10
let name = "world"

# Arithmetic & strings
print(x * 2 + 1)
print("Hello, " + name)

# If / else
if (x > 5) {
    print("big")
} else {
    print("small")
}

# While loop
let i = 0
while (i < 5) {
    print(i)
    i = i + 1
}

# Functions & recursion
fn fib(n) {
    if (n <= 1) { return n }
    return fib(n - 1) + fib(n - 2)
}
print(fib(10))

# Closures
fn make_counter() {
    let count = 0
    fn inc() { count = count + 1; return count }
    return inc
}
let c = make_counter()
print(c())   # 1
print(c())   # 2

# Lists
let nums = [1, 2, 3]
append(nums, 4)
print(nums[0])
print(len(nums))
```

---

## How It Works

```
Source code (string)
      ↓
  [ Lexer ]        src/lexer.py
      ↓
  List of Tokens   (NUMBER, IDENT, PLUS, …)
      ↓
  [ Parser ]       src/parser.py
      ↓
  AST (tree)       src/ast_nodes.py
      ↓
  [ Interpreter ]  src/interpreter.py
      ↓
  Output / Values
```

### Three stages

**Lexer** — walks the source string character by character and emits a flat list of typed tokens. Knows nothing about grammar.

**Parser** — consumes tokens using recursive-descent parsing. Each grammar rule is a method. The call stack IS the parse tree while parsing. Produces an AST.

**Interpreter** — walks the AST recursively. `_exec_*` for statements, `_eval_*` for expressions. Variables live in `Environment` objects chained together for scoping. Functions are first-class `LangFunction` values that close over their defining environment.

---

## Project Structure

```
toy_lang/
├── src/
│   ├── lexer.py        # Tokenizer: source string → token list
│   ├── ast_nodes.py    # AST node dataclasses
│   ├── parser.py       # Recursive-descent parser: tokens → AST
│   ├── interpreter.py  # Tree-walking interpreter: AST → execution
│   └── run.py          # Public API + REPL
├── examples/
│   └── programs.tl     # Bubble sort, prime finder in ToyLang
├── tests/
│   └── test_lang.py    # 10 test cases
├── demo.py             # Showcase demo
└── main.py             # CLI entry point
```
