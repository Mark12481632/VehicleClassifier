import base64
from io import BytesIO

import pytest
from PIL import Image

from app import LIMIT, app
from classifier import classify


def upload(data: bytes):
    return app.test_client().post(
        "/classify", data={"photo": (BytesIO(data), "photo.jpg")}
    )


def test_demo():
    page = app.test_client().get("/")
    assert b"Demo mode" in page.data and b"random" in page.data
    for _ in range(100):
        guess = classify(Image.new("RGB", (1, 1)))
        assert guess.simulated and guess.label in ("Bus", "Lorry")
        assert 51 <= guess.confidence <= 99


@pytest.mark.parametrize("fmt", ["JPEG", "PNG", "WEBP", "HEIF"])
def test_formats(fmt):
    buf = BytesIO()
    Image.new("RGB", (1600, 800), "orange").save(buf, fmt)
    response = upload(buf.getvalue())
    assert response.status_code == 200 and response.cache_control.no_store
    body = response.get_json()
    assert body["simulated"] is True
    with Image.open(BytesIO(base64.b64decode(body["preview"]))) as preview:
        assert preview.size == (1280, 640) and preview.format == "JPEG"


def test_invalid():
    assert app.test_client().post("/classify").status_code == 400
    assert upload(b"bad").status_code == 422
    assert upload(bytes(LIMIT + 1)).status_code == 413
    buf = BytesIO()
    Image.new("1", (5001, 5000)).save(buf, "PNG")
    assert upload(buf.getvalue()).status_code == 413


def test_orientation():
    buf = BytesIO()
    exif = Image.Exif()
    exif[274] = 6
    Image.new("RGB", (60, 30)).save(buf, "JPEG", exif=exif)
    with Image.open(
        BytesIO(base64.b64decode(upload(buf.getvalue()).get_json()["preview"]))
    ) as preview:
        assert preview.size == (30, 60) and not preview.getexif()
