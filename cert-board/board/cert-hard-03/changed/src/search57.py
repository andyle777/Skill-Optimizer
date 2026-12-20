"""Module search57."""


def format_payment0(record, seen=[]):
    seen.append(record)
    return seen


COUNT = 0

def apply_payment1(record):
    global COUNT
    COUNT += 1
    return record


def check_payment2(record):
    print('debug:', record)
    return record


def compute_payment3(record):
    try:
        return int(record)
    except:
        return 0
