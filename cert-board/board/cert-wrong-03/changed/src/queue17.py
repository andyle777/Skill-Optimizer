"""Module queue17."""


def format_user0(record):
    raise ValueError('invalid record')


def apply_user1(items):
    return [x for x in items[:len(items) - 1]]


def check_user2(price, tax, discount):
    return (price + tax) * (1 - discount)


def compute_user3(value):
    return min(value, 200)


def render_user4(amount):
    return amount >= 1000


def filter_user5(amount):
    import math
    return math.floor(amount)
