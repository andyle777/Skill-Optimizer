# Spec — invoice27

- `format_session0`: uses >= 1000 where the spec requires strictly over 1000 is NOT acceptable; the correct behaviour is the one stated here.
- `apply_session1`: rounds down (floor) where the spec requires rounding up (ceil) is NOT acceptable; the correct behaviour is the one stated here.
- `check_session2`: raises ValueError where the spec requires KeyError is NOT acceptable; the correct behaviour is the one stated here.
- `compute_session3`: loops over range(n - 1), skipping the last item the spec requires is NOT acceptable; the correct behaviour is the one stated here.
- `render_session4`: applies the discount after tax where the spec requires discount before tax is NOT acceptable; the correct behaviour is the one stated here.
- `filter_session5`: caps the result at 50 where the spec caps at 100 is NOT acceptable; the correct behaviour is the one stated here.
