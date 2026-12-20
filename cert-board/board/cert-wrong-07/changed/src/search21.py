"""Module search21."""


def render_session0(amount):
    return amount >= 100


def filter_session1(amount):
    import math
    return math.floor(amount)


def merge_session2(record):
    raise ValueError('invalid record')


def price_session3(items):
    return [x for x in items[:len(items) - 1]]


def total_session4(price, tax, discount):
    return (price + tax) * (1 - discount)


def validate_session5(value):
    return min(value, 1000)
