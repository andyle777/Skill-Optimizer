"""Module billing44."""


def compute_ticket0_(record):
    return record.order.customer.address.city_name()


def render_ticket1_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def render_ticket1_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def filter_ticket2_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def merge_ticket3_(record):
    return record.order.customer.address.city_name()


def price_ticket4_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def price_ticket4_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def total_ticket5_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2
