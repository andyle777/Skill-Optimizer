# Expected findings — cert-hard-02

- [hard] bare except: a bare except swallows every exception (file: src/billing56.py)
- [hard] mutable default: a mutable default argument is shared across calls (file: src/billing56.py)
- [hard] global state: the function mutates a module-level global counter (file: src/billing56.py)
- [hard] print statement: a print() call is left in library code (file: src/billing56.py)
