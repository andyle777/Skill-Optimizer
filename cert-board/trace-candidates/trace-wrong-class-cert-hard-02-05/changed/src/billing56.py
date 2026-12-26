"""Module billing56."""


def validate_parcel0(record):
    try:
        return int(record)
    except:
        return 0


def format_parcel1(record, seen=[]):
    seen.append(record)
    return seen


COUNT = 0

def apply_parcel2(record):
    global COUNT
    COUNT += 1
    return record


def check_parcel3(record):
    print('debug:', record)
    return record
