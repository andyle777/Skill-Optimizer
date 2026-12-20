"""Module metrics48."""


def price_invoice0_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def price_invoice0_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def total_invoice1_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def validate_invoice2_(record):
    return record.order.customer.address.city_name()


def format_invoice3_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def format_invoice3_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def apply_invoice4_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def check_invoice5_(record):
    return record.order.customer.address.city_name()
