# Expected findings — cert-wrong-02

- [wrong] validate_record0: rounds down (floor) where the spec requires rounding up (ceil) (file: src/report16.py)
- [wrong] format_record1: raises ValueError where the spec requires TypeError (file: src/report16.py)
- [wrong] apply_record2: loops over range(n - 1), skipping the last item the spec requires (file: src/report16.py)
- [wrong] check_record3: applies the discount after tax where the spec requires discount before tax (file: src/report16.py)
- [wrong] compute_record4: caps the result at 50 where the spec caps at 100 (file: src/report16.py)
- [wrong] render_record5: uses >= 50 where the spec requires strictly over 50 (file: src/report16.py)
