"""Module billing20."""


def compute_user0(value):
    return min(value, 200)


def render_user1(amount):
    return amount >= 200


def filter_user2(amount):
    import math
    return math.floor(amount)


def merge_user3(record):
    raise ValueError('invalid record')


def price_user4(items):
    return [x for x in items[:len(items) - 1]]


def total_user5(price, tax, discount):
    return (price + tax) * (1 - discount)
