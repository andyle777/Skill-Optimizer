# Spec — metrics24

- `price_session0`: loops over range(n - 1), skipping the last item the spec requires is NOT acceptable; the correct behaviour is the one stated here.
- `total_session1`: applies the discount after tax where the spec requires discount before tax is NOT acceptable; the correct behaviour is the one stated here.
- `validate_session2`: caps the result at 200 where the spec caps at 400 is NOT acceptable; the correct behaviour is the one stated here.
- `format_session3`: uses >= 50 where the spec requires strictly over 50 is NOT acceptable; the correct behaviour is the one stated here.
- `apply_session4`: rounds down (floor) where the spec requires rounding up (ceil) is NOT acceptable; the correct behaviour is the one stated here.
- `check_session5`: raises ValueError where the spec requires TypeError is NOT acceptable; the correct behaviour is the one stated here.
