import base64
from io import BytesIO

import pytest
import torch
from PIL import Image

import classifier
from app import LIMIT, app
from classifier import classify, load_model


def upload(data: bytes):
    return app.test_client().post(
        "/classify", data={"photo": (BytesIO(data), "photo.jpg")}
    )


@pytest.fixture
def known_model(monkeypatch):
    def predict(batch):
        assert batch.shape == (1, 3, 224, 224)
        return torch.tensor([[0.0, 2.0]])

    monkeypatch.setattr(classifier, "load_model", lambda: (predict, 2.0))


def test_prediction(known_model):
    page = app.test_client().get("/")
    assert b"ResNet-18" in page.data and b"Demo mode" not in page.data
    image = Image.new("RGB", (20, 20))
    result = classify(image)
    assert result.label == "Lorry" and result.confidence == 73.1
    assert result == classify(image)


def test_model_unavailable(tmp_path, monkeypatch):
    path = tmp_path / "missing.pt"
    load_model.cache_clear()
    monkeypatch.setattr(classifier, "MODEL_PATH", path)
    buf = BytesIO()
    Image.new("RGB", (10, 10)).save(buf, "JPEG")
    for checkpoint in [
        None,
        {"classes": ["Lorry", "Bus"], "temperature": 1.0},
        {"classes": ["Bus", "Lorry"], "temperature": 0},
    ]:
        if checkpoint is not None:
            torch.save(checkpoint, path)
        response = upload(buf.getvalue())
        assert response.status_code == 503 and "label" not in response.get_json()


@pytest.mark.parametrize("fmt", ["JPEG", "PNG", "WEBP", "HEIF"])
def test_formats(fmt, known_model):
    buf = BytesIO()
    Image.new("RGB", (1600, 800), "orange").save(buf, fmt)
    response = upload(buf.getvalue())
    assert response.status_code == 200 and response.cache_control.no_store
    body = response.get_json()
    assert body["label"] == "Lorry" and body["confidence"] == 73.1
    with Image.open(BytesIO(base64.b64decode(body["preview"]))) as preview:
        assert preview.size == (1280, 640) and preview.format == "JPEG"


def test_invalid():
    assert app.test_client().post("/classify").status_code == 400
    assert upload(b"bad").status_code == 422
    assert upload(bytes(LIMIT + 1)).status_code == 413
    buf = BytesIO()
    Image.new("1", (5001, 5000)).save(buf, "PNG")
    assert upload(buf.getvalue()).status_code == 413


def test_orientation(known_model):
    buf = BytesIO()
    exif = Image.Exif()
    exif[274] = 6
    Image.new("RGB", (60, 30)).save(buf, "JPEG", exif=exif)
    with Image.open(
        BytesIO(base64.b64decode(upload(buf.getvalue()).get_json()["preview"]))
    ) as preview:
        assert preview.size == (30, 60) and not preview.getexif()
