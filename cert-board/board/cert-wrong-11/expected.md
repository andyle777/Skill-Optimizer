# Expected findings — cert-wrong-11

- [wrong] total_invoice0: applies the discount after tax where the spec requires discount before tax (file: src/ledger25.py)
- [wrong] validate_invoice1: caps the result at 200 where the spec caps at 400 (file: src/ledger25.py)
- [wrong] format_invoice2: uses >= 1000 where the spec requires strictly over 1000 (file: src/ledger25.py)
- [wrong] apply_invoice3: rounds down (floor) where the spec requires rounding up (ceil) (file: src/ledger25.py)
- [wrong] check_invoice4: raises ValueError where the spec requires TypeError (file: src/ledger25.py)
- [wrong] compute_invoice5: loops over range(n - 1), skipping the last item the spec requires (file: src/ledger25.py)
