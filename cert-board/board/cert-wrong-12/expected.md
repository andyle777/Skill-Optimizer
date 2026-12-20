# Expected findings — cert-wrong-12

- [wrong] validate_item0: caps the result at 50 where the spec caps at 100 (file: src/cart26.py)
- [wrong] format_item1: uses >= 100 where the spec requires strictly over 100 (file: src/cart26.py)
- [wrong] apply_item2: rounds down (floor) where the spec requires rounding up (ceil) (file: src/cart26.py)
- [wrong] check_item3: raises ValueError where the spec requires LookupError (file: src/cart26.py)
- [wrong] compute_item4: loops over range(n - 1), skipping the last item the spec requires (file: src/cart26.py)
- [wrong] render_item5: applies the discount after tax where the spec requires discount before tax (file: src/cart26.py)
