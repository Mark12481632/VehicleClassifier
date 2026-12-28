# Code design and testing

Flask serves the page at GET / and accepts one multipart field named `photo` at POST /classify. The browser submits with Fetch. No database, remote image service or model is involved.

1. Flask caps the request at 10 MiB plus 64 KiB for multipart framing. The handler checks the file separately. Temporary upload storage can spill to disk during the request.
2. Pillow checks the bytes against supported formats, limits pixel count, scales the first frame to fit 1280 × 1280, applies EXIF orientation and converts to RGB. The preview is a fresh JPEG without the original metadata.
3. The Flask-independent classifier accepts the RGB image. It ignores the pixels and independently draws a label and an integer from 51 through 99.
4. JSON includes `label`, `confidence`, `simulated` and `preview` (Base64 JPEG). The response disallows caching. The UI only accepts simulated results. A trained version will require a deliberate UI and contract review.

Missing files return 400, excess size returns 413 and unreadable images normally return 422. The Flask development server is for local testing only.

## Verification

From the activated environment, run the same checks as GitHub Actions.

```sh
ruff check .
ruff format --check .
mypy --strict app.py classifier.py
python -m pytest -q
```

The tests generate synthetic images and check the demo flag, score bounds, format support, preview dimensions, rotation and errors. For optional Chrome checks, start the local server on port 5057 and run this command in another terminal with uv and Chrome installed.

```sh
uv run --no-project --with playwright --with pillow python tests/browser.py
```

This exercises invalid files, repeated uploads and preview rendering at three viewport sizes. It does not emulate Safari or physical devices. Regenerate pins with `uv pip compile requirements.in -o requirements.txt` after dependency changes.
