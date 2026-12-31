# KURAL — OpenVerse '26 Hackathon Edition

**Emotionally Intelligent Academic Wellbeing Companion**

> Protecting mental wellbeing before distress becomes a crisis.

**Team ThinkInnov** · OpenVerse '26 Final Demo  
Neela Rathnam K U (`Neelarathnam`) · Nashifa N (`Mohammadnashifa`) · Tharunmithran S K (`tharunmithran`)

**Core message:** Academic success should never come at the cost of mental wellbeing.

---

## 1. Project overview

KURAL turns student conversations into interpretable emotional indicators, tracks change over time, and offers personalized, explainable, **non-clinical** academic wellbeing support.

This repository is the **OpenVerse '26 hackathon edition** derived from the existing KURAL research project. Original research algorithms, model weights, and evaluation methodology are preserved. New work focuses on product readiness, demo reliability, explainability UX, public deployment readiness, and submission materials.

---

## 2. Problem

Students face exam stress, emotional exhaustion, anxiety, confusion, reduced motivation, and isolation. Common tools rely on generic chatbots, static questionnaires, single-label sentiment, or isolated mood checks — and often miss multidimensional emotional change across conversations.

## 3. Solution

1. Fine-tuned **RoBERTa-large** 7-class emotion recognition  
2. **Seven-dimensional** emotional profiling  
3. Longitudinal analytics: **TEDA**, **ESI**, **ABRE**  
4. Explainable insights (“Why this insight?”)  
5. Adaptive academic micro-interventions  

KURAL is **not** a medical diagnosis system and does not replace professional mental healthcare.

---

## 4. Innovation

| Capability | What judges see |
|---|---|
| Multidimensional emotion | 7 emotions + confidence + probability distribution |
| 7D wellbeing profile | Interactive radar + dimension indicators |
| Temporal intelligence | TEDA drift / improving-stable-worsening patterns + emotional journey chart |
| Stability | ESI score and explanation |
| Burnout risk estimation | ABRE factors + non-clinical disclaimer |
| Explainability | Transparent “Why this insight?” (rule-based; not SHAP/LIME) |
| Demo mode | One-click scenarios; synthetic history clearly labeled |

---

## 5. Seven-dimensional framework

Stress · Anxiety · Depressive Affect · Positive Affect · Cognitive Clarity · Social Connectedness · Motivation

Emotion probabilities are projected onto this space using the preserved research mapping methodology.

## 6. TEDA · ESI · ABRE

- **TEDA** — Temporal Emotion Drift Analysis (≥3 history points)  
- **ESI** — Emotional Stability Index  
- **ABRE** — Academic Burnout Risk Estimation (risk estimate, not diagnosis)

## 7. Architecture

See [docs/architecture.md](docs/architecture.md) and `OpenVerse_26_Final_Submission/System_Architecture.png`.

```text
Conversation → Safety → RoBERTa-large → 7D mapping → TEDA/ESI/ABRE → Explainable support → UI/Demo
```

## 8. Technology stack

- **Frontend:** React (Vite), Recharts, Tailwind CSS (Vercel-ready)
- **Backend:** FastAPI, Pydantic (Hugging Face Spaces Docker-ready)
- **Model:** Fine-tuned RoBERTa-large (`model/kural-roberta`)
- **Optional reply LLM:** Ollama (when running locally)
- **Persistence:** Local file store (default) / optional Supabase

## 9. Model methodology & previously reported results

**Classifier:** RoBERTa-large · 7 emotion classes  
**Inference:** genuine Transformers inference (no silent fake outputs)

### Emotion classification (previously reported research results)

| Metric | Value |
|---|---|
| Test accuracy | 65.13% |
| Macro F1 | 60.78% |
| Weighted F1 | 65.31% |

Per-class F1 (previously reported): Joy 0.8265 · Sadness 0.7885 · Anxiety 0.6417 · Neutral 0.4630 · Confusion 0.5094 · Anger 0.6349 · Optimism 0.3908

### Seven-dimensional regression agreement (previously reported)

| Metric | Value | Note |
|---|---|---|
| Tolerance accuracy (±0.15) | 89.18% | **Not** classification accuracy |
| RMSE | 0.0944 | |
| R² | 0.5098 | Substantial unexplained variance remains |

These figures are labeled as **previously reported research results**. Local evaluation artifacts may contain alternate runs; no additional metrics are fabricated.

---

## 10. Installation & startup

### Prerequisites

- Python 3.10+  
- Node.js 18+  
- ~4–8 GB RAM recommended for RoBERTa-large CPU inference  
- Model weights in `model/kural-roberta/` (`model.safetensors`, tokenizer, `config.json`)

Large weight files are excluded from Git (see `.gitignore`).

### Backend (local)

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Watch for `[KURAL] RoBERTa loaded` and `/health` → `"pipeline_mode": "roberta"`.

### Frontend (local)

```bash
cd kural
npm install
npm run dev
```

Open `http://localhost:5173` (Judge demo without login: `http://localhost:5173/demo`).

### Production deployment

- **Backend (Hugging Face Spaces, Docker SDK, free CPU Basic 16 GB RAM):** see `hf_space/` and `scripts/deploy_hf_space.py`.
- **Frontend (Vercel):** connect GitHub repo with Root Directory `kural`, Build Command `npm run build`, Output Directory `dist`, and environment variable `VITE_API_URL=https://<your-hf-space>.hf.space/api`.

---

## 11. Demo scenarios

| ID | Purpose | Inference |
|---|---|---|
| `exam_stress` | Live emotion + 7D + explainability | Live |
| `progressive_exhaustion` | Drift / ESI / ABRE worsening pattern | Live message + **synthetic** history |
| `recovery` | Improving pattern | Live message + **synthetic** history |
| `academic_confusion` | Confusion + task decomposition support | Live |

Synthetic histories are **explicitly labeled** in the UI and API (`synthetic: true`).

---

## 12. Responsible AI & known limitations

- Non-clinical disclaimer; not a diagnostic system.
- Dedicated crisis safety pathway independent of emotion scores.
- Uncertainty communication and transparent rule-based explainability (not SHAP/LIME).
- No real student conversations in public demos.
- RoBERTa-large CPU latency is ~10–35s per request.
- Weaker previously reported F1 on Optimism and Neutral.
- TEDA/ESI require ≥3 interactions (or labeled synthetic demo history).

---

## 13. Team ThinkInnov

| Member | GitHub | Focus branch |
|---|---|---|
| Neela Rathnam K U | `@Neelarathnam` | `feature/ai-backend` |
| Nashifa N | `@Mohammadnashifa` | `feature/frontend-ui` |
| Tharunmithran S K | `@tharunmithran` | `feature/testing-deployment` |

Only genuine, individually authored commits represent each member's contributions.

## 14. Research attribution & disclosure

Built on the existing KURAL research codebase (RoBERTa-large emotion recognition, 7D framework, TEDA/ESI/ABRE, explainability concepts). OpenVerse '26 edition adds productization, judge demo mode, AI transparency UX, deployment packaging, and submission documentation. AI-assisted development tools (including NexusCode as required by hackathon rules) were used transparently without concealing prior research.

---

## License / use

Hackathon demonstration and academic research continuity. Do not present KURAL as a clinical product.
