# VehicleClassifier

Upload a photo to classify it as a bus or lorry. The local ResNet-18 classifier trained on 4,000 photos achieved 96.75% accuracy on 400 screened test images. Confidence is an estimate for these two classes.

The app requires a trusted `models/vehicle.pt` checkpoint. It is already present on the training Mac. For a fresh clone, follow the [training instructions](docs/dataset.md) in a separate terminal before starting the server. The repository excludes model weights and photos.

## Start on macOS

Run these commands in Terminal from the repository folder with Python 3.14 installed.

```sh
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m flask run --port 5057
```

Open [the app](http://127.0.0.1:5057). Press Control-C in Terminal to stop it. For later sessions repeat only the activation and Flask commands.

- [User guide](docs/user-guide.md)
- [Web design](docs/web-design.md)
- [Code design and testing](docs/code-design.md)
- [Open Images IDs, selection and training results](docs/dataset.md)
