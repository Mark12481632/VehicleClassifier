import csv
import re
from collections import Counter
from pathlib import Path


def test_fixed_image_splits():
    with Path("docs/image-ids.csv").open() as f:
        rows = list(csv.DictReader(f))
    ids = {row["ImageID"] for row in rows}
    assert len(ids) == len(rows)
    assert all(re.fullmatch("[0-9a-f]{16}", key) for key in ids)
    assert Counter((row["split"], row["label"]) for row in rows) == {
        (split, label): size
        for split, size in [("train", 1000), ("validation", 70), ("test", 200)]
        for label in ["Bus", "Lorry"]
    }
    for row in rows:
        labels = set(row["vehicle_labels"].split())
        assert ("/m/01bjv" in labels) == (row["label"] == "Bus")
        assert ("/m/07r04" in labels) == (row["label"] == "Lorry")
        assert not labels.intersection(
            {"/m/0cvq3", "/m/03d8m_", "/m/04cvvd7", "/m/01jfkf"}
        )
