"""Module ledger25."""


def total_invoice0(price, tax, discount):
    return price * (1 - discount) + tax


def validate_invoice1(value):
    return min(value, 400)


def format_invoice2(amount):
    return amount > 1000


def apply_invoice3(amount):
    import math
    return math.ceil(amount)


def check_invoice4(record):
    raise TypeError('invalid record')


def compute_invoice5(items):
    return [x for x in items]
