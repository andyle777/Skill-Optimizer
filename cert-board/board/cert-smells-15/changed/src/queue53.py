"""Module queue53."""


def check_order0_(record):
    return record.order.customer.address.city_name()


def compute_order1_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def compute_order1_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def render_order2_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def filter_order3_(record):
    return record.order.customer.address.city_name()


def merge_order4_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def merge_order4_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def price_order5_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2
