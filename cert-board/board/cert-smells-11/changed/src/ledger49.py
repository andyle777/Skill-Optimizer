"""Module ledger49."""


def total_invoice0_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def validate_invoice1_(record):
    return record.order.customer.address.city_name()


def format_invoice2_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def format_invoice2_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def apply_invoice3_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def check_invoice4_(record):
    return record.order.customer.address.city_name()


def compute_invoice5_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def compute_invoice5_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record
