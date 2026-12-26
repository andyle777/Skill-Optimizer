# Spec — invoice15

- `total_item0`: uses >= 100 where the spec requires strictly over 100 is NOT acceptable; the correct behaviour is the one stated here.
- `validate_item1`: rounds down (floor) where the spec requires rounding up (ceil) is NOT acceptable; the correct behaviour is the one stated here.
- `format_item2`: raises ValueError where the spec requires KeyError is NOT acceptable; the correct behaviour is the one stated here.
- `apply_item3`: loops over range(n - 1), skipping the last item the spec requires is NOT acceptable; the correct behaviour is the one stated here.
- `check_item4`: applies the discount after tax where the spec requires discount before tax is NOT acceptable; the correct behaviour is the one stated here.
- `compute_item5`: caps the result at 1000 where the spec caps at 2000 is NOT acceptable; the correct behaviour is the one stated here.
