TaiTaiPhish

<p align="center">
<img src="https://raw.githubusercontent.com/Ayaanology/TaiTaiPhish/main/docs/assets/hero-light.svg" alt="TaiTaiPhish Banner" width="100%">
</p>

# TaiTaiPhish — Phishing Detection & Investigation Dashboard

A web application for investigating potentially malicious URLs. TaiTaiPhish provides a React interface and a FastAPI backend around an integrated phishing-URL detection engine.

> **Model provenance:** The detection engine and its trained model are based on the open-source `fraudurl` project by Amruthjithraj V.R. This repository's application/dashboard layer is an adaptation and extension; it does not claim authorship of the upstream model, its training data, or its published evaluation results. See [THIRD_PARTY_NOTICES.md](https://github.com/amruth112/fraudurl-detector/blob/main/THIRD_PARTY_NOTICES.md).

## Application features
- Individual URL scanning and verdict display.
- Risk probability and model-provided explanation output from the integrated engine.
- Bulk URL processing through supported CSV/TXT upload workflows.
- Email-text link extraction and scanning, where enabled by the backend.
- Scan history and dashboard statistics backed by SQLite.
- Local-development account/session functionality in the updated prototype. This is not production-ready authentication.

## Architecture
- **Frontend:** React, JavaScript, Vite and CSS.
- **Backend:** Python, FastAPI and Uvicorn.
- **Detection engine:** integrated `fraudurl` standalone/package implementation.
- **Storage:** SQLite for local application records.
- **Model:** upstream LightGBM tree models exported to JSON and evaluated by the upstream engine.

The upstream offline model uses URL-derived features. It analyses URL text and does not load or inspect the destination webpage. Optional domain enrichment may perform DNS/RDAP lookups according to the upstream engine's configuration.

## Run locally
Requirements: Python 3.9+ and Node.js/npm. Check `RUN_LOCAL.md` for the exact commands supplied with this version.

1. Create and activate a Python virtual environment.
2. Install backend dependencies with `pip install -r backend/requirements.txt`.
3. Install frontend dependencies with `cd frontend && npm install`.
4. Start the backend using the entrypoint documented in `RUN_LOCAL.md`.
5. Start the frontend using `npm run dev` from `frontend`.
6. Open the local URL printed by Vite.

## Project history
- **Initial application iteration:** integrated the existing `fraudurl` engine into a basic web application.
- **TaiTaiPhish iteration:** extended the application interface and workflow, including the additional dashboard and investigation features present in this codebase.

The second iteration continues to use the same upstream detection engine. UI/backend changes do not make the underlying trained model independently trained.

## Limitations
- A URL-only model cannot reliably determine what a webpage actually displays.
- Model outputs are decision-support signals, not guarantees that a URL is safe or malicious.
- The local account/session implementation is a development prototype, not production-grade authentication.
- Do not deploy publicly with real user data until authentication, authorization, input validation, rate limiting, secrets handling, database access and HTTPS have been reviewed.

## Credits
See [THIRD_PARTY_NOTICES.md](https://github.com/amruth112/fraudurl-detector/blob/main/THIRD_PARTY_NOTICES.md) for the upstream project, model and bundled-data notices.
