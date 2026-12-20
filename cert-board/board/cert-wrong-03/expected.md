# Expected findings — cert-wrong-03

- [wrong] format_user0: raises ValueError where the spec requires LookupError (file: src/queue17.py)
- [wrong] apply_user1: loops over range(n - 1), skipping the last item the spec requires (file: src/queue17.py)
- [wrong] check_user2: applies the discount after tax where the spec requires discount before tax (file: src/queue17.py)
- [wrong] compute_user3: caps the result at 200 where the spec caps at 400 (file: src/queue17.py)
- [wrong] render_user4: uses >= 1000 where the spec requires strictly over 1000 (file: src/queue17.py)
- [wrong] filter_user5: rounds down (floor) where the spec requires rounding up (ceil) (file: src/queue17.py)
