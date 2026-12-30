# KURAL â€” OpenVerse '26 Hackathon Edition

**Emotionally Intelligent Academic Wellbeing Companion**

> Protecting mental wellbeing before distress becomes a crisis.

**Team ThinkInnov** Â· OpenVerse '26 Final Demo  
Neela Rathnam K U Â· Nashifa N Â· Tharunmithran S K

**Core message:** Academic success should never come at the cost of mental wellbeing.

---

## 1. Project overview

KURAL turns student conversations into interpretable emotional indicators, tracks change over time, and offers personalized, explainable, **non-clinical** academic wellbeing support.

This repository is the **OpenVerse '26 hackathon edition** derived from the existing KURAL research project. Original research algorithms, model weights, and evaluation methodology are preserved. New work focuses on product readiness, demo reliability, explainability UX, and submission materials.

---

## 2. Problem

Students face exam stress, emotional exhaustion, anxiety, confusion, reduced motivation, and isolation. Common tools rely on generic chatbots, static questionnaires, single-label sentiment, or isolated mood checks â€” and often miss multidimensional emotional change across conversations.

## 3. Solution

1. Fine-tuned **RoBERTa-large** 7-class emotion recognition  
2. **Seven-dimensional** emotional profiling  
3. Longitudinal analytics: **TEDA**, **ESI**, **ABRE**  
4. Explainable insights (â€œWhy this insight?â€)  
5. Adaptive academic micro-interventions  

KURAL is **not** a medical diagnosis system and does not replace professional mental healthcare.

---

## 4. Innovation (why this is not a generic chatbot)

| Capability | What judges see |
|---|---|
| Multidimensional emotion | 7 emotions + confidence + probability distribution |
| 7D wellbeing profile | Interactive radar + dimension indicators |
| Temporal intelligence | TEDA drift / improving-stable-worsening patterns |
| Stability | ESI score and explanation |
| Burnout risk estimation | ABRE factors + non-clinical disclaimer |
| Explainability | Transparent â€œWhy this insight?â€ (rule-based; not SHAP/LIME) |
| Demo mode | One-click scenarios; synthetic history clearly labeled |

---

## 5. Seven-dimensional framework

Stress Â· Anxiety Â· Depressive Affect Â· Positive Affect Â· Cognitive Clarity Â· Social Connectedness Â· Motivation

Emotion probabilities are projected onto this space using the preserved research mapping methodology.

## 6. TEDA Â· ESI Â· ABRE

- **TEDA** â€” Temporal Emotion Drift Analysis (â‰¥3 history points)  
- **ESI** â€” Emotional Stability Index  
- **ABRE** â€” Academic Burnout Risk Estimation (risk estimate, not diagnosis)

## 7. Architecture

See [docs/architecture.md](docs/architecture.md).

```text
Conversation â†’ Safety â†’ RoBERTa-large â†’ 7D mapping â†’ TEDA/ESI/ABRE â†’ Explainable support â†’ UI/Demo
```

## 8. Technology stack

- Frontend: React (Vite), Recharts, Tailwind  
- Backend: FastAPI  
- Model: Fine-tuned RoBERTa-large (`model/kural-roberta`)  
- Optional reply LLM: Ollama  
- Persistence: local file store (default) / optional Supabase  

## 9. Model methodology & previously reported results

**Classifier:** RoBERTa-large Â· 7 emotion classes  
**Inference:** genuine local Transformers inference (no silent fake outputs)

### Emotion classification (previously reported research results)

| Metric | Value |
|---|---|
| Test accuracy | 65.13% |
| Macro F1 | 60.78% |
| Weighted F1 | 65.31% |

Per-class F1 (previously reported): Joy 0.8265 Â· Sadness 0.7885 Â· Anxiety 0.6417 Â· Neutral 0.4630 Â· Confusion 0.5094 Â· Anger 0.6349 Â· Optimism 0.3908

### Seven-dimensional regression agreement (previously reported)

| Metric | Value | Note |
|---|---|---|
| Tolerance accuracy (Â±0.15) | 89.18% | **Not** classification accuracy |
| RMSE | 0.0944 | |
| RÂ² | 0.5098 | Substantial unexplained variance remains |

These figures are labeled as **previously reported research results**. Local eval artifacts may contain alternate evaluation runs; do not invent additional metrics.

---

## 10. Screenshots

Place captured UI screenshots in `docs/screenshots/` after local verification:

- Landing  
- Demo Scenario 1  
- Seven-dimensional radar + probabilities  
- Why this insight / TEDA-ESI-ABRE  
- AI Transparency  

---

## 11. Installation & startup

### Prerequisites

- Python 3.10+  
- Node.js 18+  
- ~4â€“8 GB RAM recommended for RoBERTa-large CPU inference  
- Model weights in `model/kural-roberta/` (`model.safetensors`, tokenizer, `config.json`)

Large weight files are **not** committed to Git (see `.gitignore`). Obtain them from the research teamâ€™s secure model store.

### Backend

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Watch for: `[KURAL] RoBERTa loaded` and `/health` â†’ `"pipeline_mode": "roberta"`.

### Frontend

```bash
cd kural
npm install
npm run dev
```

Open http://localhost:5173  
Judge demo (no account): http://localhost:5173/demo

### Demo login (full app)

- `student@kural.ai` / `student123`

---

## 12. Environment

See `backend/.env.example`.

Critical variables:

- `KURAL_ROBERTA_MODEL_PATH=model/kural-roberta`  
- `KURAL_USE_SUPABASE=0` for local demo  

Never commit real API keys.

---

## 13. Demo scenarios

| ID | Purpose | Inference |
|---|---|---|
| `exam_stress` | Live emotion + 7D + explainability | Live |
| `progressive_exhaustion` | Drift / ESI / ABRE worsening pattern | Live message + **synthetic** history |
| `recovery` | Improving pattern | Live message + **synthetic** history |
| `academic_confusion` | Confusion + task decomposition support | Live |

Synthetic histories are **explicitly labeled** in the UI and API (`synthetic: true`).

---

## 14. Testing

See [docs/Testing_Summary.md](docs/Testing_Summary.md) for executed cases and pass/fail status.

---

## 15. Responsible AI

- Non-clinical disclaimer  
- Dedicated crisis safety pathway (does not rely on emotion scores alone)  
- Uncertainty communication  
- Privacy-conscious default local storage  
- No real student conversations in public demos  

Crisis resources (India-focused examples in safety module): iCall, Vandrevala Foundation, IASP directory.

---

## 16. Known limitations

- RoBERTa-large is heavy for free hosting; full inference is validated locally.  
- Weaker previously reported F1 on Optimism / Neutral.  
- TEDA/ESI need â‰¥3 interactions (or synthetic demo history).  
- Explanations are rule-based pipeline attributions, not SHAP/LIME.  

---

## 17. Future scope

Calibrated uncertainty UX, institutional counselor dashboards with stronger privacy controls, lighter deployment variants, and broader multilingual support â€” without claiming clinical validation.

---

## 18. Team ThinkInnov

| Member | Focus branch (proposed) |
|---|---|
| Neela Rathnam K U | `feature/ai-backend` |
| Nashifa N | `feature/frontend-ui` |
| Tharunmithran S K | `feature/testing-deployment` |

Update contribution notes to match **actual** commits.

## 19. Research attribution

Built on the existing KURAL research codebase (RoBERTa emotion recognition, 7D framework, TEDA/ESI/ABRE, explainability concepts). OpenVerse edition adds productization, demo mode, transparency UX, and submission packaging.

## 20. Tooling note

Development for this edition uses AI-assisted coding tools (including Cursor / NexusCode as required by organizers). Do not conceal prior research or AI assistance.

## 21. Live demo

Local: http://localhost:5173/demo  
Public URL: `https://github.com/Neelarathnam/KURAL-OpenVerse-26`

---

## License / use

Hackathon demonstration and academic research continuity. Do not present KURAL as a clinical product.

