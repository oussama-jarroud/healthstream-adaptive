"""Resume independent byte ranges when the public server is slow."""

import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import sleep
from urllib.request import Request, urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw"
URL = "https://physionet.org/files/challenge-2015/1.0.0/training.zip"
SIZE = 338623761  # HTTP Content-Length for v1.0.0
CHUNK = 2**20


def fetch(start):
    stop = min(start + CHUNK, SIZE)
    path = RAW / f"{start}.chunk"
    for attempt in range(6):
        offset = start + (path.stat().st_size if path.exists() else 0)
        if offset == stop:
            return path
        request = Request(URL, headers={"Range": f"bytes={offset}-{stop - 1}"})
        try:
            with urlopen(request, timeout=30) as response:
                if (
                    response.getheader("Content-Range")
                    != f"bytes {offset}-{stop - 1}/{SIZE}"
                ):
                    raise ValueError("Unexpected byte range, check PhysioNet version")
                with path.open("ab") as out:
                    shutil.copyfileobj(response, out, 16384)
            if path.stat().st_size == stop - start:
                return path
        except OSError as error:
            print(start, error, flush=True)
        sleep(2**attempt)
    raise OSError(f"Retry download for byte {start}")


def download():
    RAW.mkdir(parents=True, exist_ok=True)
    archive = RAW / "training.zip"
    if archive.exists():
        return archive
    temp = archive.with_suffix(".assembling")
    with ThreadPoolExecutor(max_workers=8) as pool, temp.open("wb") as out:
        for i, path in enumerate(pool.map(fetch, range(0, SIZE, CHUNK))):
            with path.open("rb") as part:
                shutil.copyfileobj(part, out)
            if i % 20 == 0:
                print(out.tell(), "/", SIZE, flush=True)
    with ZipFile(temp) as z:
        if z.testzip():
            raise ValueError("CRC failure in assembled archive")
    temp.rename(archive)
    return archive


if __name__ == "__main__":
    print(download())
