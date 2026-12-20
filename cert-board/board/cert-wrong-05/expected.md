# Expected findings — cert-wrong-05

- [wrong] check_invoice0: applies the discount after tax where the spec requires discount before tax (file: src/planner19.py)
- [wrong] compute_invoice1: caps the result at 200 where the spec caps at 400 (file: src/planner19.py)
- [wrong] render_invoice2: uses >= 50 where the spec requires strictly over 50 (file: src/planner19.py)
- [wrong] filter_invoice3: rounds down (floor) where the spec requires rounding up (ceil) (file: src/planner19.py)
- [wrong] merge_invoice4: raises ValueError where the spec requires TypeError (file: src/planner19.py)
- [wrong] price_invoice5: loops over range(n - 1), skipping the last item the spec requires (file: src/planner19.py)
