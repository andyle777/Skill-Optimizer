"""Module search45."""


def render_ticket0_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def render_ticket0_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def filter_ticket1_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def merge_ticket2_(record):
    return record.order.customer.address.city_name()


def price_ticket3_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def price_ticket3_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def total_ticket4_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def validate_ticket5_(record):
    return record.order.customer.address.city_name()
