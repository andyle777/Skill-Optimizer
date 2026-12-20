# Expected findings — cert-hard-04

- [hard] global state: the function mutates a module-level global counter (file: src/notifyx58.py)
- [hard] print statement: a print() call is left in library code (file: src/notifyx58.py)
- [hard] bare except: a bare except swallows every exception (file: src/notifyx58.py)
- [hard] mutable default: a mutable default argument is shared across calls (file: src/notifyx58.py)
