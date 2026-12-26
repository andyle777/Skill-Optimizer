"""Module planner55."""


def total_invoice0(record):
    print('debug:', record)
    return record


def validate_invoice1(record):
    try:
        return int(record)
    except:
        return 0


def format_invoice2(record, seen=[]):
    seen.append(record)
    return seen


COUNT = 0

def apply_invoice3(record):
    global COUNT
    COUNT += 1
    return record
