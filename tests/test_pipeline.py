import hashlib
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pytest
import wfdb

from src.ingestion.inventory import (
    COLUMNS,
    discover,
    extract,
    inventory,
    parse_comments,
    verify_manifest,
)
from src.processing.batch import counts
from src.processing.counts import map_rows, reduce_rows


def test_discovery(tmp_path):
    with pytest.raises(ValueError):
        discover(tmp_path)
    for name in ("a104s.hea", "a103l.hea", "ignore.dat"):
        (tmp_path / name).touch()
    assert [h.stem for h in discover(tmp_path)] == ["a103l", "a104s"]


@pytest.mark.parametrize("comment,label", [("False alarm", 0), ("True alarm", 1)])
def test_comments(comment, label):
    assert parse_comments(["Asystole", comment]) == ("Asystole", label)
    with pytest.raises(ValueError):
        parse_comments(["Asystole", "possible true alarm"])


def test_integrity(tmp_path):
    with ZipFile(tmp_path / "bad.zip", "w") as z:
        z.writestr("training/../escaped.hea", "test")
    with pytest.raises(ValueError):
        extract(tmp_path / "bad.zip", tmp_path)
    value = b"header"
    with ZipFile(tmp_path / "sample.zip", "w") as z:
        z.writestr("training/a103l.hea", value)
        z.writestr(
            "training/SHA256SUMS", hashlib.sha256(value).hexdigest() + "  a103l.hea"
        )
    folder = tmp_path / "training"
    members = extract(tmp_path / "sample.zip", tmp_path)
    assert verify_manifest(folder, members)
    (folder / "a103l.hea").write_bytes(b"changed")
    with pytest.raises(ValueError):
        verify_manifest(folder, members)
    with pytest.raises(ValueError):
        extract(tmp_path / "sample.zip", tmp_path)


def test_inventory_keeps_failures_and_stops_at_alarm(tmp_path):
    # Synthetic WFDB fixture with a missing value after second 300.
    x = np.arange(330, dtype=float)[:, None]
    x[[0, 315]] = np.nan
    wfdb.wrsamp(
        "a103l",
        fs=1,
        units=["mV"],
        sig_name=["II"],
        p_signal=x,
        fmt=["16"],
        comments=["Asystole", "False alarm"],
        write_dir=str(tmp_path),
    )
    (tmp_path / "a103l.dat").rename(tmp_path / "a103l.mat")
    header = tmp_path / "a103l.hea"
    header.write_text(header.read_text().replace(".dat", ".mat"))
    (tmp_path / "a104s.hea").write_text(header.read_text().replace("a103l", "a104s"))
    (tmp_path / "ALARMS").write_text("a103l,Asystole,0\na104s,Asystole,0\n")
    (tmp_path / "RECORDS").write_text("a103l\na104s\n")
    frame, checks = inventory(tmp_path)
    assert not checks["mat_pairs"]
    assert frame.decode_status.tolist() == ["ok", "invalid"]
    assert frame.iloc[0].missing_ratio == pytest.approx(1 / 300)
    assert frame.iloc[0].constant_channels_last_10s == 0
    assert frame.iloc[1].error
    with pytest.raises(ValueError):
        counts(frame)


def test_aggregation():
    frame = pd.DataFrame(
        [
            {
                "record_id": str(i),
                "alarm_type": "Asystole",
                "label": label,
                "decode_status": "ok",
            }
            for i, label in enumerate([0, 1, 1])
        ],
        columns=COLUMNS,
    )
    lines = frame.to_csv(index=False).splitlines()
    reduced = list(reduce_rows(sorted(map_rows(lines))))
    assert reduced == ["Asystole,0\t1", "Asystole,1\t2"]
    assert counts(frame).recordings.tolist() == [1, 2]
