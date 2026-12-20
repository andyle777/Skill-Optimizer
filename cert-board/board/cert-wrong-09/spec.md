# Spec — archive23

- `merge_session0`: raises ValueError where the spec requires TypeError is NOT acceptable; the correct behaviour is the one stated here.
- `price_session1`: loops over range(n - 1), skipping the last item the spec requires is NOT acceptable; the correct behaviour is the one stated here.
- `total_session2`: applies the discount after tax where the spec requires discount before tax is NOT acceptable; the correct behaviour is the one stated here.
- `validate_session3`: caps the result at 50 where the spec caps at 100 is NOT acceptable; the correct behaviour is the one stated here.
- `format_session4`: uses >= 200 where the spec requires strictly over 200 is NOT acceptable; the correct behaviour is the one stated here.
- `apply_session5`: rounds down (floor) where the spec requires rounding up (ceil) is NOT acceptable; the correct behaviour is the one stated here.
