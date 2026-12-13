# ATHENA — An Intelligent Adaptive AI Assistant for Personalized Learning and Skill Development

V0.1 is a local diagnostic build. FastAPI confirms receipt of messages. No AI model or API key is involved. React keeps chat in memory and saves preferences in browser localStorage. Speech recognition may use a remote browser service. Avoid sensitive speech.

## Start on the prepared laptop

Open two PowerShell terminals in the ATHENA project root. In the first run

```powershell
.\backend\.venv\Scripts\python.exe -m uvicorn main:app --app-dir backend --reload --reload-dir backend
```

In the second run

```powershell
npm.cmd --prefix frontend run dev -- --strictPort
```

Open http://localhost:5173 in Chrome or Edge. API docs are at http://127.0.0.1:8000/docs. Stop each server with Ctrl+C. Keep these ports because the frontend API address and allowed browser origins depend on them.

## Fresh Windows setup

Tested with Python 3.13.14, Node 22.6.0 and npm 10.8.2. Run once from the project root before starting on a fresh checkout.

```powershell
python -m venv backend\.venv
.\backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.lock
npm.cmd --prefix frontend ci
```

backend/requirements.txt defines the allowed dependency ranges. The lock snapshot records tested versions.

## Repeatable checks

```powershell
.\backend\.venv\Scripts\python.exe -m pip check
.\backend\.venv\Scripts\python.exe -m unittest discover -s backend -v
npm.cmd --prefix frontend run build
```

## Interactive V0.1 acceptance

- Send text and confirm a labeled diagnostic with the correct preferences. Try 12,001 characters and confirm a validation message.
- Change tone and pace, play audio before saving and test Stop. The default speaker approximates identity through pitch. Installed voices vary and override that pitch choice.
- Save and reload in the same browser and origin. Verify all selections persist.
- Allow the microphone, dictate a short phrase and verify the transcript waits for Send. Check typing still works if permission is denied.
- Stop FastAPI and check the offline indicator after the next five-second poll. Restart and verify recovery.

See [roadmap and V0.2 plan](PROJECT_ROADMAP.md), [verification history](DEVELOPMENT_LOG.md) and [development rules](AGENTS.md).
