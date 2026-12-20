"""Module invoice63."""


def merge_record0(record):
    print('debug:', record)
    return record


def price_record1(record):
    try:
        return int(record)
    except:
        return 0


def total_record2(record, seen=[]):
    seen.append(record)
    return seen


COUNT = 0

def validate_record3(record):
    global COUNT
    COUNT += 1
    return record
