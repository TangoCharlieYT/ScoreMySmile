# ScoreMySmile

ScoreMySmile is a local webcam-based expression challenge. The browser captures a
still image for each round; a Flask API detects a face and runs a Hugging Face
image-classification model to return softmax scores.

> This is an expression-classification demo, not a way to determine someone's
> internal feelings or diagnose a mental-health condition. Predictions can be
> inaccurate and are affected by training-data limitations, lighting, pose, and
> other factors.

## Demo

![Dashboard](./assets/demo1.png)
![Gameplay](./assets/demo2.png)
![Result](./assets/demo3.png)

## Architecture

![System architecture](./assets/architecture.png)
![Model pipeline](./assets/model.png)

## Requirements

- Windows, macOS, or Linux
- Python 3.11, 3.12, or 3.13 (with `venv` and `pip`)
- A webcam and a modern browser
- Internet access the first time the model is loaded

## Set up

Run these commands from the repository root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m backend.app
```

> On macOS/Linux, activate with `source .venv/bin/activate`. To avoid `pip` caching large wheels (like PyTorch) on your `C:` drive, pass `--no-cache-dir` or set `PIP_CACHE_DIR` to a folder on `D:`.

Open <http://127.0.0.1:5000> and allow camera access. The model is downloaded
and cached locally inside `.cache/huggingface` in the project directory on its
first prediction (so it does not fill your user profile on `C:`). Set
`SCOREMYSMILE_CACHE_DIR` (or `HF_HOME`) if you want to store weights elsewhere,
and set `SCOREMYSMILE_MODEL_ID` before starting the server to use a different
Hugging Face image-classification model.

```powershell
$env:SCOREMYSMILE_MODEL_ID = "organization/model-name"
python -m backend.app
```

## Tests

Install dev dependencies and run the test suite inside the activated `.venv`:

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest
```

> Using `python -m pytest` runs through Python directly instead of `.venv\Scripts\pytest.exe`, which Windows Smart App Control may block.

The API rejects invalid or oversized images and requests where no face is
detected. Captured images are processed in memory and are not saved by this app.

## Model notes

The default model, [`trpakov/vit-face-expression`](https://huggingface.co/trpakov/vit-face-expression),
is a ViT fine-tuned on FER2013. Its model card reports 71.16% test accuracy on
that dataset and notes generalization limitations. Accuracy figures from
different datasets or evaluation protocols are not directly comparable; model
changes should be benchmarked on the same held-out examples before adoption.

One candidate to benchmark is
[`Tanneru/Facial-Emotion-Detection-BEIT-Large`](https://huggingface.co/Tanneru/Facial-Emotion-Detection-BEIT-Large).
Its model card self-reports roughly 74.6 to 75.0% on its cleaned AffectNet
evaluation and lists an Apache 2.0 license, but it has about 300 million
parameters versus 85.8 million for the current model. Those scores are not an
apples-to-apples comparison, and the larger model may be slower and more
expensive to host. It is a candidate, not a verified upgrade.

## Current architecture and deployment

- `frontend/`: static HTML, CSS, and browser JavaScript
- `backend/`: Flask API, face detection, and model inference
- `tests/`: API validation and inference-response tests

The current app is a single local Flask service and is not yet configured for
production hosting. In particular, its PyTorch model download and inference
requirements need to be evaluated against the limits of any serverless host
before choosing a deployment architecture.
