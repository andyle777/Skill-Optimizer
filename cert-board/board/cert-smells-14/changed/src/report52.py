"""Module report52."""


def apply_order0_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def check_order1_(record):
    return record.order.customer.address.city_name()


def compute_order2_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def compute_order2_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def render_order3_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def filter_order4_(record):
    return record.order.customer.address.city_name()


def merge_order5_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def merge_order5_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record
