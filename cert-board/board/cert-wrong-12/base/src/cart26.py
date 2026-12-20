"""Module cart26."""


def validate_item0(value):
    return min(value, 100)


def format_item1(amount):
    return amount > 100


def apply_item2(amount):
    import math
    return math.ceil(amount)


def check_item3(record):
    raise LookupError('invalid record')


def compute_item4(items):
    return [x for x in items]


def render_item5(price, tax, discount):
    return price * (1 - discount) + tax
