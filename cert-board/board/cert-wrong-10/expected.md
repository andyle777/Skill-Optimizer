# Expected findings — cert-wrong-10

- [wrong] price_session0: loops over range(n - 1), skipping the last item the spec requires (file: src/metrics24.py)
- [wrong] total_session1: applies the discount after tax where the spec requires discount before tax (file: src/metrics24.py)
- [wrong] validate_session2: caps the result at 200 where the spec caps at 400 (file: src/metrics24.py)
- [wrong] format_session3: uses >= 50 where the spec requires strictly over 50 (file: src/metrics24.py)
- [wrong] apply_session4: rounds down (floor) where the spec requires rounding up (ceil) (file: src/metrics24.py)
- [wrong] check_session5: raises ValueError where the spec requires TypeError (file: src/metrics24.py)
