# Spec — report16

- `validate_record0`: rounds down (floor) where the spec requires rounding up (ceil) is NOT acceptable; the correct behaviour is the one stated here.
- `format_record1`: raises ValueError where the spec requires TypeError is NOT acceptable; the correct behaviour is the one stated here.
- `apply_record2`: loops over range(n - 1), skipping the last item the spec requires is NOT acceptable; the correct behaviour is the one stated here.
- `check_record3`: applies the discount after tax where the spec requires discount before tax is NOT acceptable; the correct behaviour is the one stated here.
- `compute_record4`: caps the result at 50 where the spec caps at 100 is NOT acceptable; the correct behaviour is the one stated here.
- `render_record5`: uses >= 50 where the spec requires strictly over 50 is NOT acceptable; the correct behaviour is the one stated here.
