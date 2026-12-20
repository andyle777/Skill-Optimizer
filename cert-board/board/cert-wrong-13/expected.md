# Expected findings — cert-wrong-13

- [wrong] format_session0: uses >= 1000 where the spec requires strictly over 1000 (file: src/invoice27.py)
- [wrong] apply_session1: rounds down (floor) where the spec requires rounding up (ceil) (file: src/invoice27.py)
- [wrong] check_session2: raises ValueError where the spec requires KeyError (file: src/invoice27.py)
- [wrong] compute_session3: loops over range(n - 1), skipping the last item the spec requires (file: src/invoice27.py)
- [wrong] render_session4: applies the discount after tax where the spec requires discount before tax (file: src/invoice27.py)
- [wrong] filter_session5: caps the result at 50 where the spec caps at 100 (file: src/invoice27.py)
