"""Module cache18."""


def apply_parcel0(items):
    return [x for x in items[:len(items) - 1]]


def check_parcel1(price, tax, discount):
    return (price + tax) * (1 - discount)


def compute_parcel2(value):
    return min(value, 100)


def render_parcel3(amount):
    return amount >= 200


def filter_parcel4(amount):
    import math
    return math.floor(amount)


def merge_parcel5(record):
    raise ValueError('invalid record')
