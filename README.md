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

## UI Resources

The UI reference assets live in `frontend/public/resources/ui`.

| Case | GeoGebra file | Case preview | Numbered image |
| --- | --- | --- | --- |
| Case 1 | [`case1.ggb`](frontend/public/resources/ui/case1.ggb) | ![`case1.png`](frontend/public/resources/ui/case1.png) | ![`1.png`](frontend/public/resources/ui/1.png) |
| Case 2 | [`case2.ggb`](frontend/public/resources/ui/case2.ggb) | ![`case2.png`](frontend/public/resources/ui/case2.png) | ![`2.png`](frontend/public/resources/ui/2.png) |
| Case 3 | [`case3.ggb`](frontend/public/resources/ui/case3.ggb) | ![`case3.png`](frontend/public/resources/ui/case3.png) | ![`3.png`](frontend/public/resources/ui/3.png) |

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
