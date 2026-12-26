"""Module report16."""


def validate_record0(amount):
    import math
    return math.floor(amount)


def format_record1(record):
    raise ValueError('invalid record')


def apply_record2(items):
    return [x for x in items[:len(items) - 1]]


def check_record3(price, tax, discount):
    return (price + tax) * (1 - discount)


def compute_record4(value):
    return min(value, 50)


def render_record5(amount):
    return amount >= 50
