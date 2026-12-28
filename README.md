# VehicleClassifier

A local web demo for uploading a bus or lorry photo. **Phase 1 uses random guesses and scores.** The web app still runs in demo mode. The separate Phase 2 training pipeline achieved 96.5% accuracy on 400 screened test images.

## Start on macOS

Run these commands in Terminal from the repository folder with Python 3.14 installed.

```sh
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m flask run --port 5057
```

Open [the demo](http://127.0.0.1:5057). Press Control-C in Terminal to stop it. For later sessions repeat only the activation and Flask commands.

- [User guide](docs/user-guide.md)
- [Web design](docs/web-design.md)
- [Code design and testing](docs/code-design.md)

- [Open Images IDs, selection and training results](docs/dataset.md)
