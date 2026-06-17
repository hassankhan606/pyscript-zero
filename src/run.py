"""
ToyLang — Public API + REPL
============================
run(source)  — execute a source string
repl()       — interactive shell
"""

from .lexer       import Lexer, LexerError
from .parser      import Parser, ParseError
from .interpreter import Interpreter, RuntimeError_


def run(source: str, output_fn=None) -> list[str]:
    """
    Execute a ToyLang source string.
    Returns a list of printed lines (useful for testing).
    """
    collected = []
    out = output_fn or (lambda s: (print(s), collected.append(s)))
    if output_fn is None:
        def out(s):
            print(s)
            collected.append(s)

    try:
        tokens  = Lexer(source).tokenize()
        ast     = Parser(tokens).parse()
        interp  = Interpreter(output_fn=out)
        interp.run(ast)
    except (LexerError, ParseError, RuntimeError_) as e:
        msg = str(e)
        print(msg)
        collected.append(msg)

    return collected


def repl():
    """Interactive REPL — type ToyLang code, see results immediately."""
    from .lexer       import Lexer, LexerError
    from .parser      import Parser, ParseError
    from .interpreter import Interpreter, RuntimeError_, Environment

    print("ToyLang REPL  (type 'exit' to quit, 'help' for examples)")
    print("=" * 50)

    interp = Interpreter()
    env    = interp.globals

    while True:
        try:
            line = input(">>> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if not line:
            continue
        if line == "exit":
            print("Bye!")
            break
        if line == "help":
            print("""
Examples:
  let x = 10
  print(x + 5)
  let name = "world"
  print("Hello, " + name)
  fn add(a, b) { return a + b }
  print(add(3, 4))
  let i = 0
  while (i < 3) { print(i); i = i + 1 }
""")
            continue

        # Multi-line input: keep reading until braces balance
        src = line
        open_braces = line.count("{") - line.count("}")
        while open_braces > 0:
            try:
                cont = input("... ")
                src += "\n" + cont
                open_braces += cont.count("{") - cont.count("}")
            except (EOFError, KeyboardInterrupt):
                break

        try:
            tokens = Lexer(src).tokenize()
            ast    = Parser(tokens).parse()
            result = interp.run(ast, env)
            # If the last statement was an expression, show its value
            if result is not None:
                from .interpreter import _display
                print(f"= {_display(result)}")
        except (LexerError, ParseError, RuntimeError_) as e:
            print(f"Error: {e}")
        except Exception as e:
            print(f"Internal error: {e}")
