#!/usr/bin/env python3
"""
ToyLang — Entry Point
=====================
Usage:
  python main.py              # launch REPL
  python main.py script.tl   # run a .tl file
  python main.py -c "code"   # run inline code
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from src.run import run, repl

if len(sys.argv) == 1:
    repl()

elif sys.argv[1] == "-c":
    if len(sys.argv) < 3:
        print("Usage: python main.py -c \"code\"")
        sys.exit(1)
    run(sys.argv[2])

else:
    path = sys.argv[1]
    if not os.path.exists(path):
        print(f"File not found: {path}")
        sys.exit(1)
    with open(path) as f:
        run(f.read())
