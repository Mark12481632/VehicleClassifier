# Bus and lorry training data

[Image IDs](image-ids.csv) records the fixed split. Treat ImageID as text to preserve leading zeroes. Each row identifies one photo, its official split, class and relevant positive labels. No photos are stored here.

## Sources

[Open Images V7](https://storage.googleapis.com/openimages/web/download_v7.html) provides the [human-verified training labels](https://storage.googleapis.com/openimages/v7/oidv7-train-annotations-human-imagelabels.csv), [test labels](https://storage.googleapis.com/openimages/v7/oidv7-test-annotations-human-imagelabels.csv) and [class names](https://storage.googleapis.com/openimages/v7/oidv7-class-descriptions.csv). The annotations are provided by Google under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This list filters and groups their labels.

For each row, substitute the split and exact ID into the image URL below.

```text
https://open-images-dataset.s3.amazonaws.com/{split}/{ImageID}.jpg
```

## Selection

The [training](https://storage.googleapis.com/openimages/v6/oidv6-train-annotations-bbox.csv), [validation](https://storage.googleapis.com/openimages/v5/validation-annotations-bbox.csv) and [test](https://storage.googleapis.com/openimages/v5/test-annotations-bbox.csv) bounding boxes linked from V7 identify the vehicles. We also checked [validation labels](https://storage.googleapis.com/openimages/v7/oidv7-val-annotations-human-imagelabels.csv). The manifest is the authoritative list for reproducing this run.

| Split | Bus | Lorry |
| --- | ---: | ---: |
| Training | 2,000 | 2,000 |
| Validation | 70 | 70 |
| Test | 200 | 200 |

Some image-level IDs were unavailable from the image mirror. We switched to boxed images, sampling from the available training annotations during download and the full validation and test annotations. We preferred large boxes, giving trailer, garbage and tow trucks priority. The box_area column is the largest eligible box as a fraction of the photo. Group, depiction and inside boxes were ignored. Training uses the whole photo.

Bus is /m/01bjv and Truck is /m/07r04. The selected labels column also records relevant subtypes, including trailer truck /m/078my, garbage truck /m/02cv4w and tow truck /m/04cnwn. We excluded known pickups, monster trucks, kei trucks, forklifts and mixed bus/lorry labels.

An automated [CLIP screen](https://huggingface.co/timm/vit_base_patch32_clip_224.openai) compared truck images against descriptions of commercial vehicles and alternatives such as pickups, SUVs, vans and toys. We retained commercial matches. The training set includes likely rigid and articulated lorries. Body types have not been individually verified. A 64-bit horizontal difference hash excluded candidates within five bits of an earlier selection. Similar scenes may remain.

This is a screened sample biased towards prominent vehicles. Results may differ on small, obscured or unusual vehicles. The classifier always chooses between two classes, even on unrelated images.

## Reproduce training

Use Python 3.12 in a separate environment from the web app. From the repository root run the following commands.

```sh
python3.12 -m venv data/env
source data/env/bin/activate
python -m pip install -r ml/requirements.txt
python ml/download.py docs/image-ids.csv
python ml/train.py
```

The downloader caches resized JPEGs up to 512 pixels per side in data/photos. The manifest already incorporates screening. No CLIP installation is needed to reuse it. Upstream images can disappear. Check download errors before training. Keep data and models out of Git.

The script starts from [ImageNet ResNet-18 weights](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.resnet18.html). It scales RGB images to 224 × 224, applies ImageNet normalisation and randomly flips training images horizontally. It trains the final residual stage and a two-output linear layer using AdamW for six epochs with seed 42. The earlier layers stay frozen. Hardware and library differences may affect repeat runs.

## Training set expansion

The first 2,540 data rows are unchanged. The final 2,000 rows add 1,000 training photos per class from the complete training annotations. We considered 1,020 additional bus candidates and 2,100 additional truck candidates. The same automated truck screening and duplicate checks applied to the additions. Five near matches were skipped. Validation and test membership stayed fixed.

## Reading the results

Each epoch is one pass through the training set. Examples seen is cumulative. Training accuracy counts predictions during that pass as the weights change. Validation uses the same 140 photos after each pass. **Bold** marks the epoch with the lowest validation loss, which determines the saved model.

Both runs used 200 test photos per class. Recall measures the share of each class identified correctly. Cross-entropy penalises confident mistakes. The Brier score measures the mean squared error of the predicted lorry probability. Lower values are better for both measures.

## First run with 2,000 training photos

On an M1 Max the six training and validation passes took 17 seconds, excluding setup, download and final testing. Epoch two had the lowest validation cross-entropy. Temperature scaling on the same 140 validation images fitted a divisor of 2.1005. Apply it to logits before softmax. Confidence estimates can still be wrong.

| Epoch | Examples seen | Training correct | Training accuracy | Validation correct | Validation accuracy | Validation loss |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 2,000 | 1,845 | 92.25% | 128 | 91.43% | 0.29593 |
| **2** | 4,000 | 1,973 | 98.65% | 126 | 90.00% | 0.29435 |
| 3 | 6,000 | 1,995 | 99.75% | 127 | 90.71% | 0.32661 |
| 4 | 8,000 | 1,996 | 99.80% | 128 | 91.43% | 0.34001 |
| 5 | 10,000 | 1,995 | 99.75% | 129 | 92.14% | 0.29702 |
| 6 | 12,000 | 1,998 | 99.90% | 127 | 90.71% | 0.36396 |

On the held-out test set, bus recall was 95.5% and lorry recall was 97.5%. Test cross-entropy was 0.10749 and the Brier score was 0.02798. [Full results](metrics-2000.json)

| Actual class | Predicted bus | Predicted lorry |
| --- | ---: | ---: |
| Bus | 191 | 9 |
| Lorry | 5 | 195 |

The first model classified 386 of 400 held-out photos correctly (96.5%).

## Current run with 4,000 training photos

We retrained from ImageNet weights. Six passes took 28.8 seconds on the M1 Max, excluding setup and final testing. Epoch one had the lowest validation cross-entropy. The fitted temperature was 1.8692.

| Epoch | Examples seen | Training correct | Training accuracy | Validation correct | Validation accuracy | Validation loss |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **1** | 4,000 | 3,789 | 94.725% | 128 | 91.43% | 0.26231 |
| 2 | 8,000 | 3,957 | 98.925% | 129 | 92.14% | 0.27624 |
| 3 | 12,000 | 3,981 | 99.525% | 129 | 92.14% | 0.34952 |
| 4 | 16,000 | 3,991 | 99.775% | 129 | 92.14% | 0.39988 |
| 5 | 20,000 | 3,989 | 99.725% | 130 | 92.86% | 0.31195 |
| 6 | 24,000 | 3,991 | 99.775% | 128 | 91.43% | 0.37045 |

On the held-out test set, bus recall was 94.0% and lorry recall was 99.5%. Test cross-entropy was 0.09721 and the Brier score was 0.02472. [Full results](metrics.json)

| Actual class | Predicted bus | Predicted lorry |
| --- | ---: | ---: |
| Bus | 188 | 12 |
| Lorry | 1 | 199 |

The current model classified 387 of the same 400 photos correctly (96.75%). It correctly identified four more lorries and three fewer buses. The difference of one correct prediction is too small to establish a general improvement.

The web app reproduced these counts when all 400 test photos were uploaded. All nine automated tests passed. Chrome upload checks passed at 390 × 844, 1024 × 1366 and 1440 × 900 pixels.

## Model files

The local models/vehicle.pt checkpoint contains the state dictionary, class order, epoch and temperature. Repeating training overwrites local checkpoints and metrics. Restart the web server after replacing the checkpoint. The app loads it on the first valid upload.
