"""Module invoice15."""


def total_item0(amount):
    return amount > 100


def validate_item1(amount):
    import math
    return math.ceil(amount)


def format_item2(record):
    raise KeyError('invalid record')


def apply_item3(items):
    return [x for x in items]


def check_item4(price, tax, discount):
    return price * (1 - discount) + tax


def compute_item5(value):
    return min(value, 2000)
