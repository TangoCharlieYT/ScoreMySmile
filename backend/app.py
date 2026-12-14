import base64
import binascii
from functools import lru_cache
from io import BytesIO
import logging
import os
import re
from pathlib import Path
from threading import Lock

import cv2
import numpy as np
from flask import Flask, jsonify, request, send_from_directory
from PIL import Image, UnidentifiedImageError


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODEL_CACHE_DIR = PROJECT_ROOT / ".cache" / "huggingface"
MODEL_ID = "trpakov/vit-face-expression"
MAX_IMAGE_PIXELS = 16_000_000
IMAGE_DATA_URL = re.compile(
    r"^data:image/(?:jpeg|png|webp);base64,([A-Za-z0-9+/]*={0,2})$"
)
_CASCADE_LOCK = Lock()


def load_model(app):
    cached = app.extensions.get("emotion_model")
    if cached is not None:
        return cached

    with app.extensions["emotion_model_lock"]:
        cached = app.extensions.get("emotion_model")
        if cached is None:
            cache_dir = Path(app.config["MODEL_CACHE_DIR"])
            cache_dir.mkdir(parents=True, exist_ok=True)
            os.environ.setdefault("HF_HOME", str(cache_dir))

            from transformers import AutoImageProcessor, AutoModelForImageClassification

            model_id = app.config["MODEL_ID"]
            processor = AutoImageProcessor.from_pretrained(
                model_id, cache_dir=str(cache_dir)
            )
            model = AutoModelForImageClassification.from_pretrained(
                model_id, cache_dir=str(cache_dir)
            )
            model.eval()
            cached = (processor, model)
            app.extensions["emotion_model"] = cached

    return cached


def decode_image(data_url):
    if not isinstance(data_url, str):
        return None

    match = IMAGE_DATA_URL.fullmatch(data_url)
    if match is None:
        return None

    try:
        image_bytes = base64.b64decode(match.group(1), validate=True)
    except (binascii.Error, ValueError):
        return None

    try:
        with Image.open(BytesIO(image_bytes)) as decoded_image:
            width, height = decoded_image.size
            if width * height > MAX_IMAGE_PIXELS:
                return None
            rgb_image = np.asarray(decoded_image.convert("RGB"))
    except (Image.DecompressionBombError, UnidentifiedImageError, OSError, ValueError):
        return None

    return cv2.cvtColor(rgb_image, cv2.COLOR_RGB2BGR)


def predict_emotions(processor, model, face):
    import torch

    rgb_image = cv2.cvtColor(face, cv2.COLOR_BGR2RGB)
    inputs = processor(images=Image.fromarray(rgb_image), return_tensors="pt")

    with torch.inference_mode():
        logits = model(**inputs).logits

    probabilities = torch.softmax(logits, dim=1)[0]
    labels = model.config.id2label
    return {
        str(labels.get(index, labels.get(str(index), f"class_{index}"))).lower():
            float(probabilities[index])
        for index in range(len(probabilities))
    }


@lru_cache(maxsize=1)
def get_face_cascade():
    cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    if cascade.empty():
        raise RuntimeError("OpenCV face detector could not be loaded")
    return cascade


def crop_face(image):
    cascade = get_face_cascade()
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    with _CASCADE_LOCK:
        faces = cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)
    if len(faces) == 0:
        return None

    x, y, width, height = max(faces, key=lambda face: face[2] * face[3])
    return image[y : y + height, x : x + width]


def create_app(test_config=None):
    frontend_dir = PROJECT_ROOT / "frontend"
    model_cache_dir = (
        os.environ.get("SCOREMYSMILE_CACHE_DIR")
        or os.environ.get("HF_HOME")
        or str(DEFAULT_MODEL_CACHE_DIR)
    )
    app = Flask(__name__, static_folder=str(frontend_dir), static_url_path="")
    app.config.from_mapping(
        MAX_CONTENT_LENGTH=5 * 1024 * 1024,
        MODEL_ID=os.environ.get("SCOREMYSMILE_MODEL_ID", MODEL_ID),
        MODEL_CACHE_DIR=model_cache_dir,
    )
    if test_config:
        app.config.update(test_config)

    app.extensions["emotion_model_lock"] = Lock()

    @app.errorhandler(413)
    def request_too_large(_error):
        return jsonify({"error": "Image request is too large"}), 413

    @app.get("/")
    def index():
        return send_from_directory(app.static_folder, "index.html")

    @app.post("/predict")
    def predict():
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or "image" not in data:
            return jsonify({"error": "No image provided"}), 400

        image = decode_image(data["image"])
        if image is None:
            return jsonify({"error": "Invalid image"}), 400

        try:
            face = crop_face(image)
            if face is None:
                return jsonify({"error": "No face detected"}), 422

            processor, model = load_model(app)
            emotions = predict_emotions(processor, model, face)
        except Exception:
            app.logger.exception("Emotion prediction failed")
            return jsonify({"error": "Prediction failed"}), 500

        return jsonify({"emotions": emotions})

    return app


app = create_app()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
