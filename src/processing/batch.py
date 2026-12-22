"""Reference counts, upload preparation, and cross-engine verification."""

import argparse
import shutil
from pathlib import Path
from time import perf_counter

import pandas as pd

from src.ingestion.inventory import COLUMNS, OUT, RAW, RESULTS

KEYS = ["alarm_type", "label"]


def counts(frame):
    if list(frame) != COLUMNS or not frame.record_id.is_unique or frame.empty:
        raise ValueError("Invalid schema or recording IDs")
    if (
        not (frame.decode_status == "ok").all()
        or not frame.label.isin([0, 1]).all()
        or frame.alarm_type.isna().any()
    ):
        raise ValueError("Unvalidated records")
    return frame.groupby(KEYS).size().reset_index(name="recordings")


def prepare(stage):
    start = perf_counter()
    path = OUT / "recording_inventory.csv"
    frame = pd.read_csv(path)
    table = counts(frame)
    table.to_csv(RESULTS / "pandas.csv", index=False)
    print("Pandas read, group and write (s)", perf_counter() - start)
    print(table.to_string(index=False))
    if len(frame) != 750:
        raise ValueError("Expected full public inventory")
    (stage / "raw").mkdir(parents=True)
    (stage / "processed").mkdir()
    shutil.copyfile(path, stage / "processed" / path.name)
    for row in frame.groupby("label").head(2).itertuples():
        for suffix in (".hea", ".mat"):
            source = RAW / "training" / (row.record_id + suffix)
            shutil.copyfile(source, stage / "raw" / source.name)


def verify():
    expected = counts(pd.read_csv(OUT / "recording_inventory.csv"))
    for engine in ("pandas", "mapreduce", "spark"):
        actual = pd.read_csv(RESULTS / f"{engine}.csv").sort_values(
            KEYS, ignore_index=True
        )
        pd.testing.assert_frame_equal(actual, expected)
        print(engine, "matched", actual.recordings.sum(), "recordings")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", type=Path)
    args = parser.parse_args()
    if args.stage:
        prepare(args.stage)
    else:
        verify()
