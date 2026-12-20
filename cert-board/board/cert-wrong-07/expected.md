# Expected findings — cert-wrong-07

- [wrong] render_session0: uses >= 100 where the spec requires strictly over 100 (file: src/search21.py)
- [wrong] filter_session1: rounds down (floor) where the spec requires rounding up (ceil) (file: src/search21.py)
- [wrong] merge_session2: raises ValueError where the spec requires KeyError (file: src/search21.py)
- [wrong] price_session3: loops over range(n - 1), skipping the last item the spec requires (file: src/search21.py)
- [wrong] total_session4: applies the discount after tax where the spec requires discount before tax (file: src/search21.py)
- [wrong] validate_session5: caps the result at 1000 where the spec caps at 2000 (file: src/search21.py)
