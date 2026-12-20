"""Module cart62."""


COUNT = 0

def filter_item0(record):
    global COUNT
    COUNT += 1
    return record


def merge_item1(record):
    print('debug:', record)
    return record


def price_item2(record):
    try:
        return int(record)
    except:
        return 0


def total_item3(record, seen=[]):
    seen.append(record)
    return seen
