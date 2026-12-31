"""Rows of bits. With numpy installed they are numpy arrays, as indic-nlp-library's are. Without it, lists."""
import csv
import importlib.util
import math
import os

from tez_indic import common

HAS_NUMPY = importlib.util.find_spec('numpy') is not None


class Row(list):
    """What the functions here need of a numpy array."""

    T = property(lambda self: self)

    def tolist(self):
        return list(self)

    def __getitem__(self, i):
        found = list.__getitem__(self, i)
        return Row(found) if isinstance(i, slice) else found


def row(values):
    if HAS_NUMPY:
        import numpy
        return numpy.array(values)
    return Row(values)


def rows(values):
    return row(values) if HAS_NUMPY else Row(map(Row, values))


def total(v):
    return int(v.sum()) if hasattr(v, 'sum') else sum(v)


def line_total(line):
    if HAS_NUMPY:
        import numpy
        return numpy.sum(numpy.array(line))  # numpy adds in another order, which moves the last digit
    return math.fsum(line) or float('nan')


def dot(v1, v2):
    return float(v1.dot(v2.T)) if hasattr(v1, 'dot') else float(sum(a * b for a, b in zip(v1, v2)))


def read_table(name, start):
    """The vectors in a table of letters, and which of them count."""
    with open(os.path.join(common.get_resources_path(), 'script', name), encoding='utf-8', newline='') as f:
        lines = csv.reader(f)
        valid = next(lines).index('Valid Vector Representation')
        lines = list(lines)
    return rows([[int(x) for x in l[start:]] for l in lines]), [int(l[valid]) for l in lines]


def read_frame(name):
    """The whole table as a pandas DataFrame."""
    import pandas
    return pandas.read_csv(os.path.join(common.get_resources_path(), 'script', name), encoding='utf-8')
