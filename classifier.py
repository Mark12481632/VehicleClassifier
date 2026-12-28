"""Phase 1 demonstration only."""

from dataclasses import dataclass
from secrets import choice, randbelow

from PIL.Image import Image


@dataclass(frozen=True)
class Prediction:
    label: str
    confidence: int
    simulated: bool


def classify(image: Image) -> Prediction:
    """Ignore the pixels until a trained classifier replaces this stub."""
    return Prediction(choice(("Bus", "Lorry")), 51 + randbelow(49), True)
