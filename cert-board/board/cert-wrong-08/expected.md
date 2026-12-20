# Expected findings — cert-wrong-08

- [wrong] filter_session0: rounds down (floor) where the spec requires rounding up (ceil) (file: src/notifyx22.py)
- [wrong] merge_session1: raises ValueError where the spec requires TypeError (file: src/notifyx22.py)
- [wrong] price_session2: loops over range(n - 1), skipping the last item the spec requires (file: src/notifyx22.py)
- [wrong] total_session3: applies the discount after tax where the spec requires discount before tax (file: src/notifyx22.py)
- [wrong] validate_session4: caps the result at 50 where the spec caps at 100 (file: src/notifyx22.py)
- [wrong] format_session5: uses >= 50 where the spec requires strictly over 50 (file: src/notifyx22.py)
