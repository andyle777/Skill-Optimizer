"""Module queue41."""


def format_account0_(record):
    return record.order.customer.address.city_name()


def apply_account1_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def apply_account1_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def check_account2_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def compute_account3_(record):
    return record.order.customer.address.city_name()


def render_account4_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def render_account4_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def filter_account5_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2
