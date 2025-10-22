"""Test syntax of server.py"""

import py_compile
import sys

try:
    py_compile.compile("server.py", doraise=True)
    print("✓ Syntax OK - server.py compiles successfully")
    sys.exit(0)
except SyntaxError as e:
    print(f"✗ Syntax Error: {e}")
    sys.exit(1)
