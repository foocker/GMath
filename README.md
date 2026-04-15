# MathMover Open Clone

Open-source MathMover-style application for math teachers.

## Stack

- Frontend: Vue 3 + Vite
- Backend: FastAPI + uv

## Features

- Marketing homepage based on the provided MathMover UI references
- Dashboard with upload, prompt input, GeoGebra preview, property panel, and export actions
- Profile/settings page for configuring a Gemini-compatible API endpoint, API key, and model
- Real image + prompt generation flow through a configurable OpenAI-compatible chat completions API

## Backend

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

Backend runs on `http://127.0.0.1:8000`.

## Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on `http://127.0.0.1:5173`.

Set `VITE_API_BASE_URL` in `frontend/.env` if your backend is not on port `8000`.

# GMath
