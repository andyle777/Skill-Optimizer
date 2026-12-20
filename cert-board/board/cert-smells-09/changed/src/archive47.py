"""Module archive47."""


def merge_parcel0_(record):
    return record.order.customer.address.city_name()


def price_parcel1_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def price_parcel1_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def total_parcel2_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def validate_parcel3_(record):
    return record.order.customer.address.city_name()


def format_parcel4_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def format_parcel4_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def apply_parcel5_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2
