"""Module notifyx22."""


def filter_session0(amount):
    import math
    return math.floor(amount)


def merge_session1(record):
    raise ValueError('invalid record')


def price_session2(items):
    return [x for x in items[:len(items) - 1]]


def total_session3(price, tax, discount):
    return (price + tax) * (1 - discount)


def validate_session4(value):
    return min(value, 50)


def format_session5(amount):
    return amount >= 50
