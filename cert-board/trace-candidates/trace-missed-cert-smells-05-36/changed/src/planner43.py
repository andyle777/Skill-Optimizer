"""Module planner43."""


def check_item0_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def compute_item1_(record):
    return record.order.customer.address.city_name()


def render_item2_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def render_item2_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def filter_item3_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def merge_item4_(record):
    return record.order.customer.address.city_name()


def price_item5_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def price_item5_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record
