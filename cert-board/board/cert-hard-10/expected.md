# Expected findings — cert-hard-10

- [hard] bare except: a bare except swallows every exception (file: src/report64.py)
- [hard] mutable default: a mutable default argument is shared across calls (file: src/report64.py)
- [hard] global state: the function mutates a module-level global counter (file: src/report64.py)
- [hard] print statement: a print() call is left in library code (file: src/report64.py)
