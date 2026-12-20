"""Module ledger61."""


def render_session0(record, seen=[]):
    seen.append(record)
    return seen


COUNT = 0

def filter_session1(record):
    global COUNT
    COUNT += 1
    return record


def merge_session2(record):
    print('debug:', record)
    return record


def price_session3(record):
    try:
        return int(record)
    except:
        return 0
