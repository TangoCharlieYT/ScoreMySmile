# ScoreMySmile — Agent Guardrails

## Project Summary

- **App:** Real-time facial expression scoring web app.
- **Stack:** Python (`>=3.11,<3.14` in `.venv`) with Flask, PyTorch, Hugging Face Transformers (`trpakov/vit-face-expression`), OpenCV Haar Cascade, Pillow, and vanilla HTML/CSS/JS frontend.
- **Target Goal:** Deploy `frontend/` as a static site on GitHub Pages using in-browser `@mediapipe/tasks-vision` (Face Landmarker), while keeping the local Flask `backend/` and `tests/` intact.

## Non-Negotiable Boundaries

1. **Scope Lock:** Modify ONLY files explicitly requested or strictly required for the approved task. Never refactor untouched files, rename symbols for style, or add unrequested features.
2. **Protected Files:** NEVER edit `AGENTS.md`, `.agents/**`, `.github/workflows/**`, `.gitignore`, `assets/**`, `pyproject.toml`, `requirements*.txt`, or `.env*` unless explicitly named in the user's current prompt.
3. **Git & Branch Lock:** NEVER run state-changing Git commands (`add`, `commit`, `push`, `checkout`, `branch`, `stash`, `reset`, `rebase`) unless explicitly instructed. When Git work is authorized, work ONLY on the active feature branch (e.g., `feat/gh-pages-mediapipe`)—never commit or push directly to `main` unless explicitly approved. Read-only inspection (`git status`, `git diff`, `git log`, `git branch`) is permitted.
4. **Dependency & Download Lock:** NEVER run `pip install`, `npm install`, or trigger downloads of the ~343 MB Hugging Face model weights without explicit approval.
5. **Secrets Safety:** NEVER hardcode, print, log, or commit API keys, tokens, or `.env` values. Reference environment variable names only.
6. **Leaderboard Freeze:** Do NOT wire up, modify, or delete the existing leaderboard UI elements (`player-name`, `player-rating`, `submit-rating-btn`, `leaderboard`) until explicitly requested in a future phase.

## Mandatory Execution Protocol

1. **Plan Before Multi-File Edits:** If a task touches more than one file or changes architecture, output a brief file-by-file plan and wait for approval before editing.
2. **Surgical Diffs:** Keep edits minimal and preserve existing working behavior and error handling.
3. **Verify With Real Output:** After code changes, run `python -m pytest` inside `.venv` and report exact pass/fail counts. NEVER run bare `pytest` or `.venv\Scripts\pytest.exe` (blocked by Windows Smart App Control `os error 4551`). Never claim verification passed without running it.
4. **Token Efficiency:** Do not dump full file contents in responses. Summarize changes by file path, line range, and verification output.
