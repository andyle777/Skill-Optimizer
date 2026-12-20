# Expected findings — cert-wrong-09

- [wrong] merge_session0: raises ValueError where the spec requires TypeError (file: src/archive23.py)
- [wrong] price_session1: loops over range(n - 1), skipping the last item the spec requires (file: src/archive23.py)
- [wrong] total_session2: applies the discount after tax where the spec requires discount before tax (file: src/archive23.py)
- [wrong] validate_session3: caps the result at 50 where the spec caps at 100 (file: src/archive23.py)
- [wrong] format_session4: uses >= 200 where the spec requires strictly over 200 (file: src/archive23.py)
- [wrong] apply_session5: rounds down (floor) where the spec requires rounding up (ceil) (file: src/archive23.py)
