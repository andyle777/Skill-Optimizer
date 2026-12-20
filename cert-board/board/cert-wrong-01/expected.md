# Expected findings — cert-wrong-01

- [wrong] total_item0: uses >= 100 where the spec requires strictly over 100 (file: src/invoice15.py)
- [wrong] validate_item1: rounds down (floor) where the spec requires rounding up (ceil) (file: src/invoice15.py)
- [wrong] format_item2: raises ValueError where the spec requires KeyError (file: src/invoice15.py)
- [wrong] apply_item3: loops over range(n - 1), skipping the last item the spec requires (file: src/invoice15.py)
- [wrong] check_item4: applies the discount after tax where the spec requires discount before tax (file: src/invoice15.py)
- [wrong] compute_item5: caps the result at 1000 where the spec caps at 2000 (file: src/invoice15.py)
