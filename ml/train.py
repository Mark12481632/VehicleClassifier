"""Train a ResNet-18 head and final residual stage on the fixed image manifest."""

import csv
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import torch
from PIL import Image
from scipy.optimize import minimize_scalar
from torch import nn
from torchvision import transforms as T
from torchvision.models import ResNet18_Weights, resnet18


def read_rows():
    with open("docs/image-ids.csv") as f:
        rows = list(csv.DictReader(f))
    assert len({r["ImageID"] for r in rows}) == len(rows) == 4540
    return rows


resize = T.Compose(
    [
        T.Resize((224, 224), antialias=True),
        T.ToTensor(),
        T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ]
)


def load(row):
    with Image.open("data/photos/" + row["ImageID"] + ".jpg") as im:
        return resize(im.convert("RGB"))


def dataset(rows, split):
    part = [r for r in rows if r["split"] == split]
    with ThreadPoolExecutor(6) as pool:
        x = torch.stack(list(pool.map(load, part)))
    y = torch.tensor([int(r["label"] == "Lorry") for r in part])
    return x, y


def evaluate(model, data, device):
    x, y = data
    model.eval()
    with torch.no_grad():
        logits = torch.cat([model(b.to(device)).cpu() for b in x.split(64)])
    return logits, y


def main():
    torch.manual_seed(42)
    torch.set_num_threads(4)
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    rows = read_rows()
    model = resnet18(weights=ResNet18_Weights.DEFAULT)
    model.requires_grad_(False)
    model.fc = nn.Linear(512, 2)
    model.layer4.requires_grad_(True)
    model.to(device)
    opt = torch.optim.AdamW(
        [
            {"params": model.layer4.parameters(), "lr": 0.00008},
            {"params": model.fc.parameters(), "lr": 0.001},
        ]
    )
    loss = nn.CrossEntropyLoss()
    best = float("inf")
    Path("models").mkdir(exist_ok=True)
    x, y = dataset(rows, "train")
    val = dataset(rows, "validation")
    start = time.monotonic()
    print(device, "training", len(y), flush=True)
    history = []
    for epoch in range(1, 7):
        model.eval()
        model.layer4.train()
        correct = 0
        for idx in torch.randperm(len(y)).split(48):
            batch = x[idx]
            flip = torch.rand(len(idx)) < 0.5
            batch[flip] = batch[flip].flip(-1)
            opt.zero_grad(set_to_none=True)
            logits = model(batch.to(device))
            error = loss(logits, y[idx].to(device))
            error.backward()
            opt.step()
            correct += int((logits.detach().cpu().argmax(1) == y[idx]).sum())
        z, t = evaluate(model, val, device)
        score = loss(z, t).item()
        row = {
            "epoch": epoch,
            "seen": epoch * len(y),
            "train_correct": correct,
            "val_correct": int((z.argmax(1) == t).sum()),
            "val_loss": score,
        }
        history.append(row)
        print(row, round(time.monotonic() - start, 1), "seconds", flush=True)
        if score < best:
            best = score
            torch.save({"state": model.state_dict(), "epoch": epoch}, "models/best.pt")
    checkpoint = torch.load("models/best.pt", map_location="cpu", weights_only=True)
    model.load_state_dict(checkpoint["state"])
    z, t = evaluate(model, val, device)
    temperature = float(
        minimize_scalar(
            lambda temp: loss(z / temp, t).item(), bounds=(0.25, 5), method="bounded"
        ).x
    )
    checkpoint.update(temperature=temperature, classes=["Bus", "Lorry"])
    torch.save(checkpoint, "models/vehicle.pt")
    logits, truth = evaluate(model, dataset(rows, "test"), device)
    probs = (logits / temperature).softmax(1)
    matrix = torch.bincount(truth * 2 + probs.argmax(1), minlength=4).view(2, 2)
    report = {
        "history": history,
        "chosen_epoch": checkpoint["epoch"],
        "temperature": temperature,
        "confusion": matrix.tolist(),
        "accuracy": matrix.trace().item() / len(truth),
        "brier": float(((probs[:, 1] - truth) ** 2).mean()),
        "test_loss": loss(logits / temperature, truth).item(),
    }
    Path("docs/metrics.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report, flush=True)


if __name__ == "__main__":
    main()
