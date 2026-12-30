# KURAL OpenVerse '26 — Deployment Guide

## Local (primary / verified)

```bat
D:\KURAL-OpenVerse-26\start_openverse.bat
```

- Frontend: http://127.0.0.1:5173  
- Demo: http://127.0.0.1:5173/demo  
- Backend health: http://127.0.0.1:8000/health  

Requirements: Python 3.10+, Node 18+, ~4–8 GB RAM for RoBERTa-large CPU inference, weights at `model/kural-roberta/model.safetensors` (~1.3 GB; not in Git).

## Model size and hosting reality

| Component | Size / need | Free-host fit |
|-----------|-------------|----------------|
| RoBERTa-large weights | ~1.3 GB safetensors | Often too large for tiny free dynos |
| First CPU inference | ~30–60s observed | Cold starts risk timeouts |
| Ollama | Local daemon | Not available on most free PaaS |
| Frontend (Vite build) | Small static | Fits Vercel / Netlify |

## Recommended free strategy

1. **Frontend on Vercel** — static Vite build; set `VITE_API_URL` to the public API base.  
2. **Backend** — prefer a machine with ≥8 GB RAM (local laptop for live judging, or a Hugging Face Space with adequate resources if approved).  
3. If free backend cannot load RoBERTa-large: keep full local demo as source of truth and publish a **clearly labeled** limited demo (UI + synthetic scenarios only). Never silently fake live inference.

## Vercel frontend (when publishing is approved)

```bash
cd kural
npm run build
# Deploy dist/ with Vercel; env:
# VITE_API_URL=https://<backend-host>/api
```

CORS: set backend `CORS_ORIGINS` to the Vercel URL.

## Environment

Copy `backend/.env.example` → `backend/.env`. Never commit secrets.

## Health check contract

`GET /health` must report `pipeline_mode`, `inference_mode`, `model_present`, and `edition`.

## Current public URL status

**Pending approval / not published.** Local demo verified. Do not claim a live public URL until an actual URL is tested.
