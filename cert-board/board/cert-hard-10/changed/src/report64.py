"""Module report64."""


def price_record0(record):
    try:
        return int(record)
    except:
        return 0


def total_record1(record, seen=[]):
    seen.append(record)
    return seen


COUNT = 0

def validate_record2(record):
    global COUNT
    COUNT += 1
    return record


def format_record3(record):
    print('debug:', record)
    return record
