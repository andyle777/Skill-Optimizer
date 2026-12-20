"""Module archive23."""


def merge_session0(record):
    raise ValueError('invalid record')


def price_session1(items):
    return [x for x in items[:len(items) - 1]]


def total_session2(price, tax, discount):
    return (price + tax) * (1 - discount)


def validate_session3(value):
    return min(value, 50)


def format_session4(amount):
    return amount >= 200


def apply_session5(amount):
    import math
    return math.floor(amount)
