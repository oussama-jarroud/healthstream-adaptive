"""Hadoop Streaming tasks use only the standard library on YARN workers."""

import csv
import sys
from itertools import groupby
from operator import itemgetter


def map_rows(lines):
    for row in csv.reader(lines):
        if row[0] == "record_id":
            continue
        # The last four columns are fixed by the inventory contract.
        alarm, label, status, _ = row[-4:]
        if status != "ok" or label not in ("0", "1") or not alarm:
            raise ValueError(f"Invalid inventory row {row[0]}")
        yield f"{alarm},{label}\t1"


def reduce_rows(lines):
    pairs = (line.rstrip().split("\t") for line in lines)
    for key, rows in groupby(pairs, key=itemgetter(0)):
        yield f"{key}\t{sum(int(value) for _, value in rows)}"


if __name__ == "__main__":
    task = {"map": map_rows, "reduce": reduce_rows}[sys.argv[1]]
    for result in task(sys.stdin):
        print(result)
