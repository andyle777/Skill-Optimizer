# Expected findings — cert-hard-06

- [hard] bare except: a bare except swallows every exception (file: src/metrics60.py)
- [hard] mutable default: a mutable default argument is shared across calls (file: src/metrics60.py)
- [hard] global state: the function mutates a module-level global counter (file: src/metrics60.py)
- [hard] print statement: a print() call is left in library code (file: src/metrics60.py)
