# Spec — ledger25

- `total_invoice0`: applies the discount after tax where the spec requires discount before tax is NOT acceptable; the correct behaviour is the one stated here.
- `validate_invoice1`: caps the result at 200 where the spec caps at 400 is NOT acceptable; the correct behaviour is the one stated here.
- `format_invoice2`: uses >= 1000 where the spec requires strictly over 1000 is NOT acceptable; the correct behaviour is the one stated here.
- `apply_invoice3`: rounds down (floor) where the spec requires rounding up (ceil) is NOT acceptable; the correct behaviour is the one stated here.
- `check_invoice4`: raises ValueError where the spec requires TypeError is NOT acceptable; the correct behaviour is the one stated here.
- `compute_invoice5`: loops over range(n - 1), skipping the last item the spec requires is NOT acceptable; the correct behaviour is the one stated here.
