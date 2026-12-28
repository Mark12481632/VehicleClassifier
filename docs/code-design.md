# Code design and testing

Flask serves the page at GET / and accepts one multipart field named `photo` at POST /classify. The browser submits with Fetch. All inference runs on the server CPU without a database or external image service.

1. Flask caps the request at 10 MiB plus 64 KiB for multipart framing. The handler checks the file separately. Temporary upload storage can spill to disk during the request.
2. Pillow checks the bytes against supported formats, limits pixel count, scales the first frame to fit 1280 × 1280, applies EXIF orientation and converts to RGB. The preview is a fresh JPEG without the original metadata.
3. The Flask-independent classifier accepts the RGB image. It loads the local ResNet-18 state dictionary once per process, checks class order and temperature, and uses evaluation mode. It resizes to 224 × 224 and applies the same ImageNet normalisation as training. It divides logits by the fitted temperature before softmax.
4. JSON includes `label`, `confidence`, and `preview` (Base64 JPEG). The response disallows caching. Confidence is the higher probability expressed as a percentage rounded to one decimal. The page displays scores rounding to 100% as greater than 99.9%. A missing or incompatible checkpoint returns 503. Restart the app to pick up new weights.

Missing files return 400, excess size returns 413 and unreadable images normally return 422. The Flask development server is for local testing only.

## Verification

From the activated environment, run the same checks as GitHub Actions.

```sh
ruff check .
ruff format --check .
mypy --strict app.py classifier.py
python -m pytest -q
```

The tests generate synthetic images and use fixed logits to check calibration, missing models, format support, preview dimensions, rotation and errors. For optional Chrome checks, start the local server on port 5057 and run this command in another terminal with uv, Chrome and the original local test photos installed.

```sh
uv run --no-project --with playwright python tests/browser.py
```

This exercises invalid files, real bus and lorry uploads and preview rendering at three viewport sizes. It does not emulate Safari or physical devices. Regenerate pins with `uv pip compile requirements.in -o requirements.txt` after dependency changes.
