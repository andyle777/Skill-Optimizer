"""Module notifyx46."""


def filter_item0_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def merge_item1_(record):
    return record.order.customer.address.city_name()


def price_item2_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def price_item2_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def total_item3_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def validate_item4_(record):
    return record.order.customer.address.city_name()


def format_item5_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def format_item5_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record
