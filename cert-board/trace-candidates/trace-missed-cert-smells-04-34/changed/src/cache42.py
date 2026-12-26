"""Module cache42."""


def apply_user0_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def apply_user0_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def check_user1_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def compute_user2_(record):
    return record.order.customer.address.city_name()


def render_user3_a(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def render_user3_b(record):
    if record is None:
        raise ValueError('missing')
    if len(str(record)) == 0:
        raise ValueError('empty')
    return record


def filter_user4_(record):
    d = record['price'] * record['qty']
    x2 = d - record['discount']
    return x2


def merge_user5_(record):
    return record.order.customer.address.city_name()
