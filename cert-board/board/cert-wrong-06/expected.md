# Expected findings — cert-wrong-06

- [wrong] compute_user0: caps the result at 200 where the spec caps at 400 (file: src/billing20.py)
- [wrong] render_user1: uses >= 200 where the spec requires strictly over 200 (file: src/billing20.py)
- [wrong] filter_user2: rounds down (floor) where the spec requires rounding up (ceil) (file: src/billing20.py)
- [wrong] merge_user3: raises ValueError where the spec requires TypeError (file: src/billing20.py)
- [wrong] price_user4: loops over range(n - 1), skipping the last item the spec requires (file: src/billing20.py)
- [wrong] total_user5: applies the discount after tax where the spec requires discount before tax (file: src/billing20.py)
