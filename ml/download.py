import csv
import random
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path

import requests
from PIL import Image, ImageOps

local = threading.local()


def download(row):
    key, split = row[:2]
    path = Path("data/photos") / (key + ".jpg")
    if path.exists():
        return True
    if not hasattr(local, "http"):
        local.http = requests.Session()
    url = f"https://open-images-dataset.s3.amazonaws.com/{split}/{key}.jpg"
    for i in range(4):
        try:
            response = local.http.get(url, timeout=20)
            if response.status_code == 404:
                return False
            response.raise_for_status()
            with Image.open(BytesIO(response.content)) as im:
                im.draft("RGB", (384, 384))
                im.thumbnail((512, 512))
                ImageOps.exif_transpose(im).convert("RGB").save(
                    path.with_suffix(".tmp"), "JPEG", quality=93
                )
            path.with_suffix(".tmp").replace(path)
            return True
        except (OSError, ValueError, requests.RequestException) as exc:
            if i == 3:
                print(key, exc, flush=True)
            else:
                time.sleep(i + 1)
    return False


if __name__ == "__main__":
    Path("data/photos").mkdir(parents=True, exist_ok=True)
    with open(sys.argv[1]) as manifest:
        rows = list(csv.reader(manifest))[1:]
    random.Random(42).shuffle(rows)
    start = time.time()
    with ThreadPoolExecutor(48) as pool:
        count = 0
        for i, ok in enumerate(pool.map(download, rows), 1):
            count += ok
            if i % 250 == 0 or i == len(rows):
                print(i, count, round(time.time() - start), flush=True)
    if count != len(rows):
        sys.exit(f"{len(rows) - count} images missing. Retry before training.")
