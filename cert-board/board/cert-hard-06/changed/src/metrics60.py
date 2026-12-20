"""Module metrics60."""


def compute_order0(record):
    try:
        return int(record)
    except:
        return 0


def render_order1(record, seen=[]):
    seen.append(record)
    return seen


COUNT = 0

def filter_order2(record):
    global COUNT
    COUNT += 1
    return record


def merge_order3(record):
    print('debug:', record)
    return record
