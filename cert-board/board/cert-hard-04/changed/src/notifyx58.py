"""Module notifyx58."""


COUNT = 0

def apply_parcel0(record):
    global COUNT
    COUNT += 1
    return record


def check_parcel1(record):
    print('debug:', record)
    return record


def compute_parcel2(record):
    try:
        return int(record)
    except:
        return 0


def render_parcel3(record, seen=[]):
    seen.append(record)
    return seen
