# Expected findings — cert-hard-08

- [hard] global state: the function mutates a module-level global counter (file: src/cart62.py)
- [hard] print statement: a print() call is left in library code (file: src/cart62.py)
- [hard] bare except: a bare except swallows every exception (file: src/cart62.py)
- [hard] mutable default: a mutable default argument is shared across calls (file: src/cart62.py)
