"""Module metrics24."""


def price_session0(items):
    return [x for x in items[:len(items) - 1]]


def total_session1(price, tax, discount):
    return (price + tax) * (1 - discount)


def validate_session2(value):
    return min(value, 200)


def format_session3(amount):
    return amount >= 50


def apply_session4(amount):
    import math
    return math.floor(amount)


def check_session5(record):
    raise ValueError('invalid record')
