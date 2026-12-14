import base64
from pathlib import Path
import sys
import types

import cv2
import numpy as np
import pytest
from backend.app import DEFAULT_MODEL_CACHE_DIR, create_app, crop_face, load_model


@pytest.fixture
def client(monkeypatch):
    app = create_app({"TESTING": True})
    monkeypatch.setattr("backend.app.crop_face", lambda image: image)
    monkeypatch.setattr("backend.app.load_model", lambda _app: (None, None))
    monkeypatch.setattr(
        "backend.app.predict_emotions",
        lambda _processor, _model, _face: {
            "happy": 0.84,
            "sad": 0.11,
            "neutral": 0.05,
        },
    )
    return app.test_client()


def image_data_url():
    image = np.zeros((8, 8, 3), dtype=np.uint8)
    success, encoded = cv2.imencode(".jpg", image)
    assert success
    content = base64.b64encode(encoded).decode("ascii")
    return f"data:image/jpeg;base64,{content}"


def test_prediction_returns_probabilities(client):
    response = client.post("/predict", json={"image": image_data_url()})

    assert response.status_code == 200
    emotions = response.json["emotions"]
    assert set(emotions) == {"happy", "sad", "neutral"}
    assert sum(emotions.values()) == pytest.approx(1.0)
    assert emotions["happy"] > emotions["sad"] > emotions["neutral"]


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"image": "not-an-image"},
        {"image": "data:image/jpeg;base64,%%%"},
    ],
)
def test_invalid_image_requests_are_rejected(client, payload):
    response = client.post("/predict", json=payload)

    assert response.status_code == 400
    assert "error" in response.json


def test_oversized_requests_are_rejected(client):
    response = client.post(
        "/predict",
        data=b"x" * (5 * 1024 * 1024 + 1),
        content_type="application/json",
    )

    assert response.status_code == 413
    assert response.json["error"] == "Image request is too large"


def test_prediction_requires_a_detected_face(client, monkeypatch):
    monkeypatch.setattr("backend.app.crop_face", lambda _image: None)

    response = client.post("/predict", json={"image": image_data_url()})

    assert response.status_code == 422
    assert response.json["error"] == "No face detected"


def test_homepage_is_served_from_the_project_frontend(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"Expression Challenge App" in response.data


def test_default_model_cache_stays_inside_project(monkeypatch):
    monkeypatch.delenv("SCOREMYSMILE_CACHE_DIR", raising=False)
    monkeypatch.delenv("HF_HOME", raising=False)

    app = create_app({"TESTING": True})

    assert Path(app.config["MODEL_CACHE_DIR"]) == DEFAULT_MODEL_CACHE_DIR


def test_crop_face_returns_none_when_no_face_is_present():
    blank_image = np.zeros((64, 64, 3), dtype=np.uint8)

    assert crop_face(blank_image) is None


def test_load_model_uses_configured_project_cache_dir(tmp_path, monkeypatch):
    calls = []
    cache_dir = tmp_path / "hf_cache"

    class DummyModel:
        def eval(self):
            return self

    fake_transformers = types.ModuleType("transformers")
    fake_transformers.AutoImageProcessor = types.SimpleNamespace(
        from_pretrained=lambda model_id, **kwargs: calls.append(
            ("processor", model_id, kwargs)
        )
        or "processor"
    )
    fake_transformers.AutoModelForImageClassification = types.SimpleNamespace(
        from_pretrained=lambda model_id, **kwargs: calls.append(
            ("model", model_id, kwargs)
        )
        or DummyModel()
    )
    monkeypatch.setitem(sys.modules, "transformers", fake_transformers)
    monkeypatch.delenv("HF_HOME", raising=False)

    app = create_app({"TESTING": True, "MODEL_CACHE_DIR": str(cache_dir)})
    processor, model = load_model(app)

    assert processor == "processor"
    assert isinstance(model, DummyModel)
    assert cache_dir.is_dir()
    assert calls == [
        ("processor", "trpakov/vit-face-expression", {"cache_dir": str(cache_dir)}),
        ("model", "trpakov/vit-face-expression", {"cache_dir": str(cache_dir)}),
    ]
