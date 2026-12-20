"""Module report28."""


def apply_item0(amount):
    import math
    return math.floor(amount)


def check_item1(record):
    raise ValueError('invalid record')


def compute_item2(items):
    return [x for x in items[:len(items) - 1]]


def render_item3(price, tax, discount):
    return (price + tax) * (1 - discount)


def filter_item4(value):
    return min(value, 200)


def merge_item5(amount):
    return amount >= 50
