# Spec — cart26

- `validate_item0`: caps the result at 50 where the spec caps at 100 is NOT acceptable; the correct behaviour is the one stated here.
- `format_item1`: uses >= 100 where the spec requires strictly over 100 is NOT acceptable; the correct behaviour is the one stated here.
- `apply_item2`: rounds down (floor) where the spec requires rounding up (ceil) is NOT acceptable; the correct behaviour is the one stated here.
- `check_item3`: raises ValueError where the spec requires LookupError is NOT acceptable; the correct behaviour is the one stated here.
- `compute_item4`: loops over range(n - 1), skipping the last item the spec requires is NOT acceptable; the correct behaviour is the one stated here.
- `render_item5`: applies the discount after tax where the spec requires discount before tax is NOT acceptable; the correct behaviour is the one stated here.
