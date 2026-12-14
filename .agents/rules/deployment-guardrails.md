---
trigger: model_decision
description: "Apply whenever planning or modifying GitHub Pages deployment, GitHub Actions workflows, static asset paths, CDN/WASM imports, or runtime dependencies."
---

# Deployment & GitHub Pages Guardrails

- GitHub Pages serves only static files from `./frontend` at the subpath `/ScoreMySmile/`—never add server-side code, Python backends, or root-absolute asset paths (`/...`) that assume a domain root.
- Publish exclusively via GitHub Actions (`.github/workflows/deploy-pages.yml`) targeting `./frontend`; do not commit build artifacts or copy files into `docs/` or a `gh-pages` branch.
- Pin CDN/ESM imports for `@mediapipe/tasks-vision` and its WASM/model assets to an explicit version rather than `@latest` so live deployments do not break unexpectedly.
- Do not modify `backend/` or `tests/` when making GitHub Pages deployment changes; keep the legacy Flask app isolated and passing `python -m pytest`.
- Ensure `.env` and `.env.*` remain gitignored; document required variable names only (never values) in `.env.example` when introducing new configuration.
