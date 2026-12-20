# Spec — report28

- `apply_item0`: rounds down (floor) where the spec requires rounding up (ceil) is NOT acceptable; the correct behaviour is the one stated here.
- `check_item1`: raises ValueError where the spec requires TypeError is NOT acceptable; the correct behaviour is the one stated here.
- `compute_item2`: loops over range(n - 1), skipping the last item the spec requires is NOT acceptable; the correct behaviour is the one stated here.
- `render_item3`: applies the discount after tax where the spec requires discount before tax is NOT acceptable; the correct behaviour is the one stated here.
- `filter_item4`: caps the result at 200 where the spec caps at 400 is NOT acceptable; the correct behaviour is the one stated here.
- `merge_item5`: uses >= 50 where the spec requires strictly over 50 is NOT acceptable; the correct behaviour is the one stated here.
