# Expected findings — cert-wrong-04

- [wrong] apply_parcel0: loops over range(n - 1), skipping the last item the spec requires (file: src/cache18.py)
- [wrong] check_parcel1: applies the discount after tax where the spec requires discount before tax (file: src/cache18.py)
- [wrong] compute_parcel2: caps the result at 100 where the spec caps at 200 (file: src/cache18.py)
- [wrong] render_parcel3: uses >= 200 where the spec requires strictly over 200 (file: src/cache18.py)
- [wrong] filter_parcel4: rounds down (floor) where the spec requires rounding up (ceil) (file: src/cache18.py)
- [wrong] merge_parcel5: raises ValueError where the spec requires TypeError (file: src/cache18.py)
