# Expected findings — cert-hard-05

- [hard] print statement: a print() call is left in library code (file: src/archive59.py)
- [hard] bare except: a bare except swallows every exception (file: src/archive59.py)
- [hard] mutable default: a mutable default argument is shared across calls (file: src/archive59.py)
- [hard] global state: the function mutates a module-level global counter (file: src/archive59.py)
