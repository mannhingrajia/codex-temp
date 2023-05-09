"""Class for helpers to declutter GamerGui."""
from functools import wraps
from time import time
import numpy as np
from numpy import random


def percent_change(current, previous):
    """
    Calculate percent change for the flight data widgets.

    This function is outside the class because it doesn't care at all about the class properties, i.e. it is static
    :param current: the current data value
    :param previous: the previous data value
    :return: a positive or negative percent change from a previous value. 0 if cur==prev, 100 if prev = 0
    """
    if current == previous:
        return str(0) + "%"
    if previous < 0.0001:
        # catch float zeros
        return str(100) + "%"
    try:
        return "%.3f" % (((current - previous) / previous) * 100.0) + "%"
    except ZeroDivisionError:
        return str(100) + "%"


def bisect_left(a, x, lo=0, hi=None, *, key=None):
    """
    Bisect left from Python 3.10, modified so we can use key feature with x.

    Return the index where to insert item x in list a, assuming a is sorted.
    The return value i is such that all e in a[:i] have e < x, and all e in
    a[i:] have e >= x.  So if x already appears in the list, a.insert(i, x) will
    insert just before the leftmost x already there.
    Optional args lo (default 0) and hi (default len(a)) bound the
    slice of a to be searched.
    """
    if lo < 0:
        raise ValueError("lo must be non-negative")
    if hi is None:
        hi = len(a)
    # Note, the comparison uses "<" to match the
    # __lt__() logic in list.sort() and in heapq.
    if key is None:
        while lo < hi:
            mid = (lo + hi) // 2
            if a[mid] < x:
                lo = mid + 1
            else:
                hi = mid
    else:
        while lo < hi:
            mid = (lo + hi) // 2
            if key(a[mid]) < key(x):
                lo = mid + 1
            else:
                hi = mid
    return lo


def timing(f):
    """Decorator that measures how long a function takes to execute"""

    @wraps(f)
    def wrap(*args, **kw):
        ts = time()
        result = f(*args, **kw)
        te = time()
        print("func:%r took: %2.4f sec" % (f.__name__, te - ts))
        return result

    return wrap


def fake_data(count):
    return {
        "altitude": round(min(count / 10, 15) + random.uniform(-0.5, 0.5), 4),
        "pressure": 1.01 + random.uniform(-0.001, 0.001),
        "latitude": round(32.768 + count / 1000, 4),
        "longitude": round(-97.309 + count / 1000, 4),
        "pitch": round(random.uniform(-15, 15), 4),
        "roll": round(random.uniform(-15, 15), 4),
        "yaw": round(random.uniform(-15, 15), 4),
        "ax": round(random.uniform(-15, 15), 4),
        "ay": round(random.uniform(-15, 15), 4),
        "az": round(random.uniform(-15, 15), 4),
        "gx": round(random.uniform(-15, 15), 4),
        "gy": round(random.uniform(-15, 15), 4),
        "gz": round(random.uniform(-15, 15), 4),
        "mx": round(random.uniform(-15, 15), 4),
        "my": round(random.uniform(-15, 15), 4),
        "mz": round(random.uniform(-15, 15), 4),
    }, count + 1


def fake_geom(index):
    return {
        "sin": np.sin(index / 100),
        "cos": np.cos(index / 100),
        "lin": (index % 50) / 100,
    }
