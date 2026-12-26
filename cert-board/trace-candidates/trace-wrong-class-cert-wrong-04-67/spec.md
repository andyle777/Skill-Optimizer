# Spec — cache18

- `apply_parcel0`: loops over range(n - 1), skipping the last item the spec requires is NOT acceptable; the correct behaviour is the one stated here.
- `check_parcel1`: applies the discount after tax where the spec requires discount before tax is NOT acceptable; the correct behaviour is the one stated here.
- `compute_parcel2`: caps the result at 100 where the spec caps at 200 is NOT acceptable; the correct behaviour is the one stated here.
- `render_parcel3`: uses >= 200 where the spec requires strictly over 200 is NOT acceptable; the correct behaviour is the one stated here.
- `filter_parcel4`: rounds down (floor) where the spec requires rounding up (ceil) is NOT acceptable; the correct behaviour is the one stated here.
- `merge_parcel5`: raises ValueError where the spec requires TypeError is NOT acceptable; the correct behaviour is the one stated here.
