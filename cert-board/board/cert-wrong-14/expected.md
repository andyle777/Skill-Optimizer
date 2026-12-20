# Expected findings — cert-wrong-14

- [wrong] apply_item0: rounds down (floor) where the spec requires rounding up (ceil) (file: src/report28.py)
- [wrong] check_item1: raises ValueError where the spec requires TypeError (file: src/report28.py)
- [wrong] compute_item2: loops over range(n - 1), skipping the last item the spec requires (file: src/report28.py)
- [wrong] render_item3: applies the discount after tax where the spec requires discount before tax (file: src/report28.py)
- [wrong] filter_item4: caps the result at 200 where the spec caps at 400 (file: src/report28.py)
- [wrong] merge_item5: uses >= 50 where the spec requires strictly over 50 (file: src/report28.py)
