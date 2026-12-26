"""Module planner19."""


def check_invoice0(price, tax, discount):
    return (price + tax) * (1 - discount)


def compute_invoice1(value):
    return min(value, 200)


def render_invoice2(amount):
    return amount >= 50


def filter_invoice3(amount):
    import math
    return math.floor(amount)


def merge_invoice4(record):
    raise ValueError('invalid record')


def price_invoice5(items):
    return [x for x in items[:len(items) - 1]]
