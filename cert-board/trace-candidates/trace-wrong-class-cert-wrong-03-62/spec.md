# Spec — queue17

- `format_user0`: raises ValueError where the spec requires LookupError is NOT acceptable; the correct behaviour is the one stated here.
- `apply_user1`: loops over range(n - 1), skipping the last item the spec requires is NOT acceptable; the correct behaviour is the one stated here.
- `check_user2`: applies the discount after tax where the spec requires discount before tax is NOT acceptable; the correct behaviour is the one stated here.
- `compute_user3`: caps the result at 200 where the spec caps at 400 is NOT acceptable; the correct behaviour is the one stated here.
- `render_user4`: uses >= 1000 where the spec requires strictly over 1000 is NOT acceptable; the correct behaviour is the one stated here.
- `filter_user5`: rounds down (floor) where the spec requires rounding up (ceil) is NOT acceptable; the correct behaviour is the one stated here.
