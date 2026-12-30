# KURAL Public Demo Deployment

This guide deploys the existing React/Vite frontend to Vercel and the FastAPI API plus RoBERTa inference to Render. The backend uses the existing Supabase project for durable profiles, conversations, messages, emotion history, and burnout records. Use synthetic/test data only; this is a public college demo, not a service for real student conversations.

## Important Hosting Limit

The local RoBERTa weights are about 1.42 GB and are ignored by Git. The model must be uploaded to a Hugging Face model repository, then Render downloads it at startup. The model and PyTorch runtime also need more memory than Render's free web-service tier provides, and Render free filesystems are not suitable for this model download. Vercel and Supabase can use free tiers, but a working Render inference service will likely require a paid Render instance with sufficient memory and disk. Do not select a paid plan until you have reviewed its current price.

In Supabase mode, durable chat and prediction records stay in Supabase. Complete per-message analysis details are held in backend process memory because the current Supabase schema has no table for that object. The analysis-history endpoint therefore does not survive a Render restart; no Supabase schema change is made here.

## 1. GitHub Setup

1. Ensure this project is in a GitHub repository and that the repository is private or public according to your preference. The model weights are excluded from Git by `.gitignore`; do not force-add them.
2. Push the deployment changes and connect the same GitHub repository to both Render and Vercel.
3. Keep `.env`, `backend/.env`, Supabase keys, Hugging Face tokens, and model credentials out of commits. Configure secrets in the provider dashboards only.

From the repository root, after reviewing the staged changes:

```powershell
git status
git add DEPLOYMENT.md render.yaml backend/requirements.txt backend/.env.example backend/app/config.py backend/app/pipeline.py backend/app/db.py backend/app/supabase_store.py backend/app/main.py kural/src/api/client.js kural/vercel.json
git diff --cached --check
git commit -m "Prepare KURAL for Render and Vercel deployment"
git push origin main
```

If your deployment branch is not `main`, push that branch instead. Do not push secrets or force-add ignored model weights.

## 2. Required Environment Variables

Set these on the Render backend service, never in Vite/frontend variables:

| Variable | Value |
| --- | --- |
| `SECRET_KEY` | Render generates a random value from `render.yaml`; keep it private. |
| `KURAL_USE_SUPABASE` | `true` |
| `SUPABASE_URL` | Existing Supabase project URL. |
| `SUPABASE_KEY` | Existing service-role/secret key, backend only. Never use the `anon` key for this backend's write operations. |
| `CORS_ORIGINS` | Exact Vercel production origin, e.g. `https://your-project.vercel.app` (no path or trailing slash). |
| `KURAL_ROBERTA_MODEL_ID` | Hugging Face model repository ID, e.g. `your-account/kural-roberta-demo`. |
| `HF_TOKEN` | Only needed if the Hugging Face model repository is private. Leave unset for a public model repository. |

Render provides `PORT`; do not set it manually. `KURAL_ROBERTA_MODEL_PATH` can remain unset: the backend first checks its normal local model path and downloads `KURAL_ROBERTA_MODEL_ID` if the weights are absent. The existing `backend/.env` is for local development and must not be uploaded to Render or committed.

## 3. Existing Supabase Configuration

1. Use the existing Supabase project; do not create a replacement database.
2. Confirm the tables and policies from `database/schema_kural_app.sql` are already present. This deployment does not change that SQL file or the database schema.
3. Copy the project URL and service-role/secret key into the Render environment settings. Store neither in Vercel, source code, nor GitHub Actions variables for this setup.
4. Leave `KURAL_USE_SUPABASE=true`. Verify the backend `/health` response reports `supabase: true` and a healthy database.
5. Demo login records are seeded by the existing application. Use only synthetic/test interactions; do not enter real student information.

## 4. Render Backend Deployment

1. Create a Render Web Service from the GitHub repository, or select **New + > Blueprint** and use the root `render.yaml`.
2. Select a Python runtime. The Blueprint uses `backend` as its root directory, installs the CPU PyTorch wheel and `backend/requirements.txt`, and runs Uvicorn on Render's `$PORT`.
3. Choose an instance with enough RAM for the 1.42 GB model plus Python/PyTorch inference, and enough writable space to cache the downloaded model. Render's free tier is not expected to work for this workload.
4. Add the environment variables listed above. Set `CORS_ORIGINS` to the final Vercel production URL. Render may ask for values marked `sync: false` during Blueprint setup or in the service's Environment page.
5. Upload the model to Hugging Face before the first healthy start (see below), set `KURAL_ROBERTA_MODEL_ID`, then deploy. The model repository must include the trained weights and tokenizer/config files. The app downloads only inference files; optimizer/training checkpoint files are not needed.
6. Wait for `GET https://<render-service>.onrender.com/health` to return HTTP 200 with `status: "ok"`, `pipeline_mode: "roberta"`, and `supabase: true`. HTTP 503 means the model or Supabase dependency is unavailable; inspect Render logs and correct the environment or model repository.

### Upload the Existing Model to Hugging Face

Create a model repository on Hugging Face. A public repository does not require `HF_TOKEN` at runtime. Authenticate locally using the Hugging Face CLI; enter the token only in its prompt, never as a command argument or source value. From the repository root, upload inference artifacts from `model/kural-roberta` (at minimum `config.json`, `model.safetensors`, `tokenizer.json`, and `tokenizer_config.json`; include any calibration/tokenizer support files present). Do not upload optimizer, scheduler, RNG, or trainer-state artifacts.

The local `model/kural-roberta/model.safetensors` is about 1.42 GB. Confirm Hugging Face's current storage limits and upload requirements before proceeding. After upload, set `KURAL_ROBERTA_MODEL_ID` to the repo ID in Render.

## 5. Vercel Frontend Deployment

1. Import the same GitHub repository into Vercel.
2. Set **Root Directory** to `kural` and enable inclusion of files outside the root directory only if Vercel requires it for the monorepo checkout; the frontend itself builds within `kural`.
3. Use the Vite defaults: build command `npm run build`, output directory `dist`, install command `npm install` (or `npm ci` when supported by the project lockfile).
4. Add this Vercel environment variable for Production (and Preview only if you intend to test preview deployments):

   `VITE_API_URL=https://<render-service>.onrender.com/api`

   This value is public configuration, not a secret. Do not put Supabase or Hugging Face credentials in Vercel.
5. Deploy and copy the final production origin, then set that exact origin in Render's `CORS_ORIGINS`. Redeploy Render after changing it.

`kural/vercel.json` routes frontend paths back to `index.html` for the React single-page app. The Vite proxy to `127.0.0.1:8000` remains development-only; production API calls use `VITE_API_URL`.

## 6. Connect Frontend to Backend

The Vercel variable must include `/api`, for example:

```text
VITE_API_URL=https://kural-api.onrender.com/api
```

The browser calls the FastAPI endpoints at that origin and checks health at the same Render host's `/health`. The Render `CORS_ORIGINS` value must exactly match the Vercel website origin, such as `https://kural-demo.vercel.app`, without `/api`.

## 7. Test the Deployed Application

- Open the Render `/health` URL. Confirm HTTP 200 and `pipeline_mode: "roberta"`, `supabase: true`, and a successful database check.
- Open the Vercel site and confirm the browser has no CORS or network errors.
- Sign in using the application's synthetic demo account or create a demo account.
- Send a clearly synthetic test message and confirm the response includes an emotion, 7D state, burnout output, explanations, and recommendations.
- Refresh the site and verify conversations/history persist through Supabase. Per-message analysis history is process-memory-only and can clear after a Render restart.
- Test dashboard/history pages and the admin view using only synthetic data.
- Check Render logs for model-load or Supabase errors. Do not paste secret values into issue reports or logs.

## 8. Automatic Updates

After both providers are connected to GitHub, pushes to the configured deployment branch automatically trigger Render and Vercel deployments. For a normal change:

```powershell
git status
git add <changed-files>
git diff --cached --check
git commit -m "Describe the change"
git push origin main
```

Watch the Render and Vercel deployment logs. A frontend environment-variable change requires a new Vercel build; a backend environment-variable change requires a Render redeploy. Changes to the Hugging Face model require uploading the updated inference artifacts and redeploying/restarting Render.
