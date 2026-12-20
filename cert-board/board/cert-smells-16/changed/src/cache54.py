"""Module cache54."""


def compute_item0_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def compute_item0_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def render_item1_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def filter_item2_(record):
    return record.order.customer.address.city_name()


def merge_item3_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def merge_item3_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def price_item4_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def total_item5_(record):
    return record.order.customer.address.city_name()
