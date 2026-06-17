"""Tests for ToyLang interpreter."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.run import run

def out(code):
    lines = []
    run(code, output_fn=lambda s: lines.append(s))
    return lines

def test_arithmetic():
    assert out("print(2 + 3)") == ["5"]
    assert out("print(10 - 4)") == ["6"]
    assert out("print(3 * 4)") == ["12"]
    assert out("print(10 / 2)") == ["5"]
    assert out("print(10 % 3)") == ["1"]

def test_variables():
    assert out("let x = 42; print(x)") == ["42"]
    assert out("let a = 1; let b = 2; print(a + b)") == ["3"]

def test_strings():
    assert out('print("hello")') == ["hello"]
    assert out('print("a" + "b")') == ["ab"]
    assert out('print(len("hello"))') == ["5"]

def test_if_else():
    assert out("if (true) { print(1) } else { print(2) }") == ["1"]
    assert out("if (false) { print(1) } else { print(2) }") == ["2"]

def test_while():
    r = out("let i = 0; while (i < 3) { print(i); i = i + 1 }")
    assert r == ["0", "1", "2"]

def test_functions():
    r = out("fn add(a, b) { return a + b } print(add(3, 4))")
    assert r == ["7"]

def test_recursion():
    r = out("fn fib(n) { if (n <= 1) { return n } return fib(n-1) + fib(n-2) } print(fib(7))")
    assert r == ["13"]

def test_closures():
    r = out("""
fn make_adder(n) {
    fn add(x) { return x + n }
    return add
}
let add5 = make_adder(5)
print(add5(3))
print(add5(10))
""")
    assert r == ["8", "15"]

def test_lists():
    assert out("let a = [1,2,3]; print(a[0])") == ["1"]
    assert out("let a = [1,2,3]; print(len(a))") == ["3"]

def test_builtins():
    assert out('print(type(42))') == ["number"]
    assert out('print(type("hi"))') == ["string"]
    assert out('print(str(99))') == ["99"]

if __name__ == "__main__":
    tests = [v for k, v in globals().items() if k.startswith("test_")]
    passed = 0
    for t in tests:
        try:
            t()
            print(f"  ✓ {t.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"  ✗ {t.__name__}: {e}")
    print(f"\n{passed}/{len(tests)} tests passed")
