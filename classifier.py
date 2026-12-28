"""Local ResNet-18 inference for a single bus or lorry photo."""

import math
import pickle
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import torch
from PIL.Image import Image
from torch import nn
from torchvision import transforms as T  # type: ignore[import-untyped]
from torchvision.models import resnet18  # type: ignore[import-untyped]

MODEL_PATH = Path(__file__).resolve().parent / "models" / "vehicle.pt"
LABELS = ["Bus", "Lorry"]
preprocess = T.Compose(
    [
        T.Resize((224, 224), antialias=True),
        T.ToTensor(),
        T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ]
)


@dataclass(frozen=True)
class Prediction:
    label: str
    confidence: float


class ModelUnavailable(Exception):
    """The checkpoint is missing or incompatible."""


@lru_cache(maxsize=1)
def load_model() -> tuple[nn.Module, float]:
    try:
        checkpoint = torch.load(MODEL_PATH, map_location="cpu", weights_only=True)
        temperature = float(checkpoint["temperature"])
        if (
            checkpoint["classes"] != LABELS
            or not math.isfinite(temperature)
            or temperature <= 0
        ):
            raise ModelUnavailable
        model = resnet18(weights=None)
        model.fc = nn.Linear(512, 2)
        model.load_state_dict(checkpoint["state"])
        return model.eval(), temperature
    except (
        OSError,
        RuntimeError,
        ValueError,
        KeyError,
        TypeError,
        EOFError,
        pickle.UnpicklingError,
        IndexError,
        AttributeError,
    ) as exc:
        raise ModelUnavailable from exc


def classify(image: Image) -> Prediction:
    model, temperature = load_model()
    with torch.inference_mode():
        logits = model(preprocess(image.convert("RGB")).unsqueeze(0))
        probabilities = (logits / temperature).softmax(dim=1)[0]
        score, index = probabilities.max(dim=0)
        if not math.isfinite(score.item()):
            raise ModelUnavailable
        return Prediction(LABELS[int(index.item())], round(score.item() * 100, 1))
