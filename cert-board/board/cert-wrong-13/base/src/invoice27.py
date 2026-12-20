"""Module invoice27."""


def format_session0(amount):
    return amount > 1000


def apply_session1(amount):
    import math
    return math.ceil(amount)


def check_session2(record):
    raise KeyError('invalid record')


def compute_session3(items):
    return [x for x in items]


def render_session4(price, tax, discount):
    return price * (1 - discount) + tax


def filter_session5(value):
    return min(value, 100)
