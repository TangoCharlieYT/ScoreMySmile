---
trigger: glob
globs: "**/backend/**/*.py, **/tests/**/*.py"
description: "Flask backend, ML inference, and pytest rules for ScoreMySmile."
---

# Backend & Testing Rules

- Preserve the Flask app factory pattern (`create_app()` in `backend/app.py`) and lazy, thread-safe model initialization.
- Keep user image decoding strictly in memory (`BytesIO`); never write uploaded frames to disk.
- Maintain strict `/predict` validation (5 MB payload cap, 16 MP image cap, HTTP `422` when no frontal face is detected).
- Unit tests under `tests/` MUST mock `load_model` and `predict_emotions` so `python -m pytest` runs offline, deterministically, and without downloading Hugging Face weights.
- Always run tests via `python -m pytest` inside `.venv`. Never invoke `.venv\Scripts\pytest.exe` directly.
- Maintain Python `>=3.11,<3.14` compatibility and avoid introducing deprecated Flask or PyTorch APIs.
