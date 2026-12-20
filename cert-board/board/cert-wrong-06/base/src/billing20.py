"""Module billing20."""


def compute_user0(value):
    return min(value, 400)


def render_user1(amount):
    return amount > 200


def filter_user2(amount):
    import math
    return math.ceil(amount)


def merge_user3(record):
    raise TypeError('invalid record')


def price_user4(items):
    return [x for x in items]


def total_user5(price, tax, discount):
    return price * (1 - discount) + tax
