# Spec — search21

- `render_session0`: uses >= 100 where the spec requires strictly over 100 is NOT acceptable; the correct behaviour is the one stated here.
- `filter_session1`: rounds down (floor) where the spec requires rounding up (ceil) is NOT acceptable; the correct behaviour is the one stated here.
- `merge_session2`: raises ValueError where the spec requires KeyError is NOT acceptable; the correct behaviour is the one stated here.
- `price_session3`: loops over range(n - 1), skipping the last item the spec requires is NOT acceptable; the correct behaviour is the one stated here.
- `total_session4`: applies the discount after tax where the spec requires discount before tax is NOT acceptable; the correct behaviour is the one stated here.
- `validate_session5`: caps the result at 1000 where the spec caps at 2000 is NOT acceptable; the correct behaviour is the one stated here.
