# Spec — billing20

- `compute_user0`: caps the result at 200 where the spec caps at 400 is NOT acceptable; the correct behaviour is the one stated here.
- `render_user1`: uses >= 200 where the spec requires strictly over 200 is NOT acceptable; the correct behaviour is the one stated here.
- `filter_user2`: rounds down (floor) where the spec requires rounding up (ceil) is NOT acceptable; the correct behaviour is the one stated here.
- `merge_user3`: raises ValueError where the spec requires TypeError is NOT acceptable; the correct behaviour is the one stated here.
- `price_user4`: loops over range(n - 1), skipping the last item the spec requires is NOT acceptable; the correct behaviour is the one stated here.
- `total_user5`: applies the discount after tax where the spec requires discount before tax is NOT acceptable; the correct behaviour is the one stated here.
