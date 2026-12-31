# KURAL OpenVerse '26 — Hugging Face Space Configuration
# Deploy with: python scripts/deploy_hf_space.py

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/tmp/hf_home \
    TRANSFORMERS_CACHE=/tmp/hf_home/hub \
    HOME=/tmp/home \
    PORT=7860 \
    KURAL_USE_SUPABASE=0 \
    CORS_ORIGIN_REGEX="^https://.*\.vercel\.app$"

RUN useradd -m -u 1000 user && mkdir -p /tmp/hf_home /tmp/home /app/backend/data && chown -R 1000:1000 /tmp/hf_home /tmp/home /app

WORKDIR /app/backend

COPY requirements.docker.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.docker.txt

COPY --chown=1000:1000 backend/app ./app

USER user
EXPOSE 7860

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
