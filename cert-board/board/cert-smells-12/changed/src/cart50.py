"""Module cart50."""


def validate_user0_(record):
    return record.order.customer.address.city_name()


def format_user1_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def format_user1_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def apply_user2_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def check_user3_(record):
    return record.order.customer.address.city_name()


def compute_user4_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def compute_user4_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def render_user5_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2
