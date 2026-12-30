# KURAL System Architecture — OpenVerse '26 Edition

```text
Student Conversation
        │
        ▼
┌───────────────────────────┐
│ Input Validation          │
│ + Safety Screening        │  (keyword/pattern crisis pathway; not 7D-based)
└─────────────┬─────────────┘
              │
              ▼
┌───────────────────────────┐
│ RoBERTa-large             │  Genuine local inference
│ 7-class Emotion Classifier│  joy · neutral · anger · optimism ·
│                           │  confusion · sadness · anxiety
└─────────────┬─────────────┘
              │ probabilities + confidence
              ▼
┌───────────────────────────┐
│ 7D Emotional Mapping      │  Stress · Anxiety · Depressive Affect ·
│                           │  Positive Affect · Cognitive Clarity ·
│                           │  Social Connectedness · Motivation
└─────────────┬─────────────┘
              │
              ▼
┌───────────────────────────┐
│ Temporal Analytics        │
│  TEDA  — drift / trends   │
│  ESI   — stability index  │
│  ABRE  — burnout risk est.│
└─────────────┬─────────────┘
              │
              ▼
┌───────────────────────────┐
│ Explainable Insights      │  “Why this insight?” (rule-based attribution)
│ + Personalized Support    │  XRE micro-interventions + optional Ollama reply
└─────────────┬─────────────┘
              │
              ▼
     Interactive Dashboard / Demo Mode
```

## Stack

| Layer | Technology |
|-------|------------|
| Frontend | React (Vite), Recharts, Tailwind |
| Backend | FastAPI, Pydantic |
| Emotion model | Fine-tuned RoBERTa-large (`model/kural-roberta`) |
| Optional LLM reply | Ollama (`llama3.2`) when available |
| Persistence | Local file store by default; optional Supabase |

## Important honesty notes

- Emotion classification uses genuine RoBERTa inference.
- “Why this insight?” is transparent rule-based attribution over pipeline outputs — **not** SHAP/LIME.
- ABRE is academic burnout **risk estimation**, not a clinical diagnosis.
- Demo Scenarios 2–3 include clearly labeled synthetic historical vectors so TEDA/ESI can be shown without real student data.
# Architecture (Mermaid)

```mermaid
flowchart TD
  A[Student Conversation] --> B[Input Validation + Safety]
  B -->|crisis| S[Safety Response + Crisis Resources]
  B --> C[RoBERTa-large 7-class]
  C --> D[7D Emotional Mapping]
  D --> E[TEDA]
  D --> F[ESI]
  D --> G[ABRE]
  E --> H[Why this insight? + XRE Recommendations]
  F --> H
  G --> H
  H --> I[Chat UI / Judge Demo Mode]
```
