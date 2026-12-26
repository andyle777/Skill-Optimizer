"""Module report40."""


def validate_ticket0_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def format_ticket1_(record):
    return record.order.customer.address.city_name()


def apply_ticket2_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def apply_ticket2_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def check_ticket3_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def compute_ticket4_(record):
    return record.order.customer.address.city_name()


def render_ticket5_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def render_ticket5_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record
