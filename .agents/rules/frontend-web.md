---
trigger: glob
globs: "**/frontend/**/*"
description: "Frontend HTML, CSS, and JavaScript rules for ScoreMySmile."
---

# Frontend Rules

- Never hardcode `localhost`, `127.0.0.1`, local port numbers, or root-absolute paths starting with `/` (e.g., `/script.js`, `/style.css`). Always use relative paths (`./script.js`, `./style.css`) so the app works under the GitHub Pages project subpath (`/ScoreMySmile/`).
- Preserve webcam lifecycle safety: wait for `loadedmetadata` + `video.play()` before enabling capture, stop media tracks on error, guard against zero-dimension video frames, and always reset button states in `finally` blocks.
- Keep browser APIs compatible with HTTPS production (`navigator.mediaDevices.getUserMedia` requires a secure context).
- Run facial expression inference client-side using `@mediapipe/tasks-vision` (Face Landmarker via ESM/WASM) with clear loading and no-face states; do not depend on the local Flask `/predict` endpoint for the deployed static site.
- Do not add new unwired UI controls. Leave the existing leaderboard UI elements (`player-name`, `player-rating`, `submit-rating-btn`, `leaderboard`) untouched for now—do not wire them up or delete them unless explicitly requested.
