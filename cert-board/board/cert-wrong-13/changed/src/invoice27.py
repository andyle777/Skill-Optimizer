"""Module invoice27."""


def format_session0(amount):
    return amount >= 1000


def apply_session1(amount):
    import math
    return math.floor(amount)


def check_session2(record):
    raise ValueError('invalid record')


def compute_session3(items):
    return [x for x in items[:len(items) - 1]]


def render_session4(price, tax, discount):
    return (price + tax) * (1 - discount)


def filter_session5(value):
    return min(value, 50)
