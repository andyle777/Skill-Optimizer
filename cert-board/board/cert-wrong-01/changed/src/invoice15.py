"""Module invoice15."""


def total_item0(amount):
    return amount >= 100


def validate_item1(amount):
    import math
    return math.floor(amount)


def format_item2(record):
    raise ValueError('invalid record')


def apply_item3(items):
    return [x for x in items[:len(items) - 1]]


def check_item4(price, tax, discount):
    return (price + tax) * (1 - discount)


def compute_item5(value):
    return min(value, 1000)
