"""Module invoice39."""


def total_user0_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def total_user0_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def validate_user1_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def format_user2_(record):
    return record.order.customer.address.city_name()


def apply_user3_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def apply_user3_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def check_user4_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def compute_user5_(record):
    return record.order.customer.address.city_name()
