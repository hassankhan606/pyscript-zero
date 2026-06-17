"""
ToyLang Demo
============
Run: python demo.py

Demonstrates: variables, arithmetic, strings, if/else,
while loops, for loops, functions, recursion, closures, lists.
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from src.run import run

SEP = "─" * 48

def section(title, code):
    print(f"\n{SEP}")
    print(f"  {title}")
    print(SEP)
    print(code.strip())
    print("  Output:")
    run(code)

# ── 1. Variables & Arithmetic ────────────────────────────────
section("1. Variables & Arithmetic", """
let x = 10
let y = 3
print(x + y)
print(x * y)
print(x / y)
print(x % y)
""")

# ── 2. Strings ───────────────────────────────────────────────
section("2. Strings & Concatenation", """
let name = "ToyLang"
let version = 1
print("Hello from " + name + " v" + str(version))
print(len("hello world"))
""")

# ── 3. If / Else ─────────────────────────────────────────────
section("3. If / Else", """
let score = 85
if (score >= 90) {
    print("A")
} else if (score >= 80) {
    print("B")
} else {
    print("C")
}
""")

# ── 4. While Loop ────────────────────────────────────────────
section("4. While Loop — FizzBuzz 1-15", """
let i = 1
while (i <= 15) {
    if (i % 15 == 0) {
        print("FizzBuzz")
    } else if (i % 3 == 0) {
        print("Fizz")
    } else if (i % 5 == 0) {
        print("Buzz")
    } else {
        print(i)
    }
    i = i + 1
}
""")

# ── 5. Functions ─────────────────────────────────────────────
section("5. Functions", """
fn greet(name) {
    return "Hello, " + name + "!"
}
print(greet("World"))
print(greet("Alice"))
""")

# ── 6. Recursion ─────────────────────────────────────────────
section("6. Recursion — Fibonacci", """
fn fib(n) {
    if (n <= 1) { return n }
    return fib(n - 1) + fib(n - 2)
}
let i = 0
while (i < 10) {
    print(fib(i))
    i = i + 1
}
""")

# ── 7. Lists ─────────────────────────────────────────────────
section("7. Lists", """
let nums = [10, 20, 30, 40, 50]
print(nums[0])
print(len(nums))
append(nums, 60)
print(nums)
""")

# ── 8. Higher-order / Closures ───────────────────────────────
section("8. Closures — Counter", """
fn make_counter() {
    let count = 0
    fn increment() {
        count = count + 1
        return count
    }
    return increment
}
let counter = make_counter()
print(counter())
print(counter())
print(counter())
""")

# ── 9. Factorial iterative ───────────────────────────────────
section("9. Factorial (iterative)", """
fn factorial(n) {
    let result = 1
    let i = 1
    while (i <= n) {
        result = result * i
        i = i + 1
    }
    return result
}
print(factorial(5))
print(factorial(10))
""")

print(f"\n{SEP}")
print("  All demos complete! Run 'python main.py' for REPL.")
print(SEP)
