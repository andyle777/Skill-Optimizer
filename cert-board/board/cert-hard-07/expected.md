# Expected findings — cert-hard-07

- [hard] mutable default: a mutable default argument is shared across calls (file: src/ledger61.py)
- [hard] global state: the function mutates a module-level global counter (file: src/ledger61.py)
- [hard] print statement: a print() call is left in library code (file: src/ledger61.py)
- [hard] bare except: a bare except swallows every exception (file: src/ledger61.py)
