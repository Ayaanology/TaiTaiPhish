# FraudURL local dashboard - updated build

## First-time setup (VS Code terminal, PowerShell)

Open the `fraudurl-detector` root folder in VS Code.

### Backend
```powershell
python -m pip install -r backend/requirements.txt
```

### Frontend
```powershell
cd frontend
npm install
cd ..
```

## Run
Double-click `start.bat`, or run these in two VS Code terminals:

Terminal 1:
```powershell
python -m uvicorn backend.main:app --reload --port 8000
```

Terminal 2:
```powershell
cd frontend
npm run dev
```

Open http://localhost:3000

API health check: http://127.0.0.1:8000/api/health
API docs: http://127.0.0.1:8000/docs

## Included in this local build
- Dark purple responsive dashboard and landing/login screen
- Local account signup/login with PBKDF2 password hashing and bearer sessions
- SQLite users, sessions, scans and investigation notes
- Existing FraudURL standalone ML engine remains the URL detector
- URL scan and per-user history
- Analytics counts, verdict distribution and daily scan activity
- CSV/TXT bulk scanning (Excel workbook: export as CSV UTF-8 first)
- Email text URL extraction and scanning
- Model-provided top reasons displayed in the investigation panel

## Important limitations / safety
- This is a local-development prototype, not production authentication. Keep it on your own machine; do not expose port 8000 to the internet.
- API tokens are stored in browser localStorage for this local prototype.
- The detector judges URL text; it does not visit the destination website.
- VirusTotal, Google Safe Browsing and PhishTank are not falsely represented as active. They need API credentials and separate integration work.
- QR image decoding is not included in this first integrated update. Browser QR decoding can be added next, after selecting a supported decoder and testing image formats.
- The model's top reasons are the reasons it returns; the UI does not invent feature weights or claim a precise contribution score.
- SQLite database `fraudurl_history.db` is created automatically at the project root.
