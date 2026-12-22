"""Audit the public Challenge 2015 training release one recording at a time."""

import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
import wfdb

from .download import RAW, ROOT, SIZE, URL, download

TRAIN = RAW / "training"
OUT = ROOT / "data/processed"
RESULTS = ROOT / "results"
ALARM_SECONDS = 300
COLUMNS = [
    "record_id",
    "relative_header_path",
    "relative_signal_path",
    "sampling_frequency",
    "num_signals",
    "num_samples",
    "duration_seconds",
    "pre_alarm_samples",
    "signal_names",
    "signal_units",
    "file_size_bytes",
    "missing_values",
    "missing_ratio",
    "constant_channels_last_10s",
    "alarm_type",
    "label",
    "decode_status",
    "error",
]


def discover(folder):
    headers = sorted(folder.glob("*.hea"))
    if not headers:
        raise ValueError(f"No headers in {folder}")
    return headers


def extract(archive, raw):
    """Allow only the flat layout observed in this release. Never replace raw files."""
    with ZipFile(archive) as z:
        members = [item for item in z.infolist() if not item.is_dir()]
        names = {item.filename.lower() for item in members}
        if len(names) != len(members) or any(
            not re.fullmatch(
                r"training/(?:[a-z]\d+[ls]\.(?:hea|mat)|ALARMS|RECORDS|(?:MD5|SHA1|SHA256)SUMS)",
                item.filename,
            )
            or item.file_size > 2_000_000
            for item in members
        ):
            raise ValueError("Unexpected or duplicate archive member")
        (raw / "training").mkdir(parents=True, exist_ok=True)
        for item in members:
            data = z.read(item)  # verifies CRC even on cache hits
            target = raw / item.filename
            if target.is_symlink() or target.parent.is_symlink():
                raise ValueError(f"Unexpected link: {target}")
            if target.exists():
                if target.read_bytes() != data:
                    raise ValueError(f"Raw file differs from archive: {target}")
            else:
                with target.open("xb") as output:
                    output.write(data)
    return {Path(item.filename).name for item in members}


def verify_manifest(folder, members):
    verified = set()
    for line in (folder / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split()
        name = name.removeprefix("*").removeprefix("./").removeprefix("training/")
        if (
            name not in members
            or hashlib.sha256((folder / name).read_bytes()).hexdigest() != expected
        ):
            raise ValueError(f"Manifest mismatch for {name}")
        verified.add(name)
    return {name for name in members if name.endswith((".hea", ".mat"))} <= verified


def parse_comments(comments):
    if len(comments) != 2 or comments[1] not in ("True alarm", "False alarm"):
        raise ValueError(f"Unexpected annotation: {comments}")
    return comments[0], int(comments[1] == "True alarm")


def inspect(header, annotations):
    row = {
        "record_id": header.stem,
        "relative_header_path": "training/" + header.name,
        "decode_status": "invalid",
    }
    try:
        path = str(header.with_suffix(""))
        meta = wfdb.read_header(path)
        signal = header.with_suffix(".mat")
        if meta.record_name != header.stem or {s.file_name for s in meta.signals} != {
            signal.name
        }:
            raise ValueError("Record ID or signal reference mismatch")
        alarm, label = parse_comments(meta.comments)
        if annotations.get(header.stem) != (alarm, str(label)):
            raise ValueError("ALARMS mismatch")
        end = int(ALARM_SECONDS * meta.fs)
        if end > meta.n_frames or end <= 0:
            raise ValueError("Insufficient pre-alarm data")
        row.update(
            relative_signal_path="training/" + signal.name,
            sampling_frequency=meta.fs,
            num_signals=meta.n_signals,
            num_samples=meta.n_frames,
            duration_seconds=meta.n_frames / meta.fs,
            pre_alarm_samples=end,
            signal_names="|".join(s.name for s in meta.signals),
            signal_units="|".join(s.units for s in meta.signals),
            alarm_type=alarm,
            label=label,
            file_size_bytes=header.stat().st_size + signal.stat().st_size,
        )
        x = wfdb.read_record(path, layout="uniform", stop=end).signals.values
        if x.shape != (end, meta.n_signals):
            raise ValueError("Unexpected signal shape")
        missing = int((~np.isfinite(x)).sum())
        tail = x[-int(10 * meta.fs) :]
        constant = np.isfinite(tail).all(axis=0) & (np.ptp(tail, axis=0) == 0)
        row.update(
            missing_values=missing,
            missing_ratio=missing / x.size,
            constant_channels_last_10s=int(constant.sum()),
            decode_status="ok",
        )
    except (
        OSError,
        ValueError,
        TypeError,
        IndexError,
        KeyError,
        OverflowError,
        ZeroDivisionError,
        wfdb.io.header.HeaderSyntaxError,
    ) as error:
        row["error"] = f"{type(error).__name__}: {error}"
    return row


def inventory(folder):
    headers = discover(folder)
    records = (folder / "RECORDS").read_text().splitlines()
    with (folder / "ALARMS").open(newline="") as f:
        alarms = list(csv.reader(f))
    annotations = {name: (kind, label) for name, kind, label in alarms}
    ids = [h.stem for h in headers]
    checks = {
        "RECORDS": sorted(records) == ids,
        "ALARMS": sorted(a[0] for a in alarms) == ids,
        "mat_pairs": sorted(p.stem for p in folder.glob("*.mat")) == ids,
    }
    frame = pd.DataFrame([inspect(h, annotations) for h in headers], columns=COLUMNS)
    if frame.record_id.tolist() != ids:
        raise ValueError("Incomplete inventory")
    return frame, checks


def summarize(frame, checks, folder):
    files = [p for p in folder.iterdir() if p.is_file()]
    good = frame[frame.decode_status == "ok"]
    distributions = {
        col: good[col].value_counts().to_dict()
        for col in [
            "sampling_frequency",
            "duration_seconds",
            "num_signals",
            "alarm_type",
            "label",
        ]
    }
    return {
        "files": len(files),
        "extensions": Counter(p.suffix or "none" for p in files),
        "extracted_bytes": sum(p.stat().st_size for p in files),
        "headers": len(frame),
        "decoded": len(good),
        "invalid": len(frame) - len(good),
        "checks": checks,
        "distributions": distributions,
        "channels": good.signal_names.str.split("|", regex=False)
        .explode()
        .value_counts()
        .to_dict()
        if len(good)
        else {},
        "missing_values": int(good.missing_values.sum()),
        "records_with_constant_channel_last_10s": int(
            (good.constant_channels_last_10s > 0).sum()
        ),
        "records_with_missing": int((good.missing_values > 0).sum()),
        "inspected_values": int((good.pre_alarm_samples * good.num_signals).sum()),
    }


def build():
    archive = download()
    if archive.stat().st_size != SIZE:
        raise ValueError("Unexpected ZIP length. Preserve and inspect local copy.")
    with archive.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    members = extract(archive, RAW)
    frame, checks = inventory(TRAIN)
    checks["members"] = members == {p.name for p in TRAIN.iterdir()}
    checks["sha256_manifest"] = verify_manifest(TRAIN, members)
    checks["public_count"] = len(frame) == 750
    report = summarize(frame, checks, TRAIN)
    report.update(source=URL, archive_bytes=SIZE, sha256=digest, crc="passed")
    OUT.mkdir(exist_ok=True, parents=True)
    RESULTS.mkdir(exist_ok=True)
    frame.to_csv(OUT / "recording_inventory.csv", index=False, lineterminator="\n")
    frame.loc[frame.decode_status != "ok", ["record_id", "error"]].to_csv(
        RESULTS / "decode_errors.csv", index=False
    )
    (RESULTS / "summary.json").write_text(json.dumps(report, indent=2) + "\n")
    if report["invalid"] or not all(checks.values()):
        raise ValueError(
            "Review results/summary.json and decode_errors.csv before processing"
        )
    return frame, report


if __name__ == "__main__":
    print(json.dumps(build()[1], indent=2))
