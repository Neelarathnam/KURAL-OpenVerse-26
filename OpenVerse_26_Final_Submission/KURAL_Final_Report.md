# KURAL — Final Hackathon Report
## OpenVerse '26 · Round 3 Final Demo · Team ThinkInnov

**Project:** KURAL — Emotionally Intelligent Academic Wellbeing Companion  
**Tagline:** Protecting mental wellbeing before distress becomes a crisis.  
**Members:** Neela Rathnam K U · Nashifa N · Tharunmithran S K  
**Edition path:** `KURAL-OpenVerse-26` (derived from existing KURAL research; original preserved)

---

## 1. Title Page

KURAL · OpenVerse '26 Final Report · Team ThinkInnov · Non-clinical academic wellbeing AI

## 2. Executive Summary

KURAL helps students understand emotional strain during academic life by combining genuine RoBERTa-large emotion inference, seven-dimensional emotional profiling, and longitudinal indicators (TEDA, ESI, ABRE). The OpenVerse edition productizes existing research into a judge-ready application with demo scenarios, explainability UX, responsible-AI messaging, and transparent documentation.

## 3. Introduction

Academic success pressure can harm mental wellbeing. KURAL is designed as an early supportive companion — not a clinical diagnostic product.

## 4. Problem Statement

Students experience examination stress, exhaustion, anxiety, confusion, reduced motivation, and isolation. Support tools often respond too generically or too late.

## 5. Existing Solutions

Common approaches include generic chatbot wellbeing apps, static questionnaires, single-label sentiment analysis, self-reported mood tracking, and isolated emotional observations.

## 6. Limitations of Existing Solutions

These approaches often miss multidimensional emotional states and meaningful change across conversations, and may over-claim certainty without transparent methodology.

## 7. Proposed Solution

Conversation → safety screening → RoBERTa emotion classification → 7D mapping → TEDA/ESI/ABRE → explainable insight → personalized academic support → interactive UI/demo.

## 8. Innovation and Uniqueness

Multidimensional + longitudinal + explainable support in one working system, with honest labeling of synthetic demo history and non-clinical limits. Not a generic chatbot wrapper.

## 9. System Architecture

See `docs/architecture.md` and `docs/figures/System_Architecture.svg`.

```text
Student Conversation
  → Input Validation + Safety Screening
  → RoBERTa-large 7-class Emotion Classification
  → Seven-Dimensional Emotional Profiling
  → TEDA / ESI / ABRE
  → Explainable Insights + Personalized Support
  → Interactive Dashboard / Judge Demo Mode
```

## 10. Technology Stack

| Layer | Technology |
|-------|------------|
| Frontend | React (Vite), Recharts, Tailwind |
| Backend | FastAPI, Pydantic |
| Emotion model | Fine-tuned RoBERTa-large |
| Optional LLM reply | Ollama (`llama3.2`) when available |
| Persistence | Local file store (default); optional Supabase |

## 11. Dataset and Model Methodology

The research edition uses emotion datasets and mapping logic developed during the original KURAL project. The OpenVerse edition preserves those artifacts and does not retrain models.

## 12. RoBERTa Emotion Classification

Fine-tuned RoBERTa-large classifies seven emotions: joy, neutral, anger, optimism, confusion, sadness, anxiety. Inference is local and genuine. Weights live under `model/kural-roberta` and are excluded from normal Git history.

## 13. Seven-Dimensional Emotional Profiling

Emotion probabilities are mapped onto Stress, Anxiety, Depressive Affect, Positive Affect, Cognitive Clarity, Social Connectedness, and Motivation using the preserved research mapping approach.

## 14. TEDA, ESI, and ABRE

Existing modules were present in research code and are now integrated into the live pipeline and demo responses. ABRE is academic burnout **risk estimation**, not a diagnosis.

## 15. Explainable AI

“Why this insight?” surfaces emotion, confidence, contributing dimensions, history, recommendation rationale, uncertainty, and limitations. Attribution method is rule-based pipeline explanation — **not** SHAP/LIME.

## 16. Implementation Journey

1. Inspected original KURAL research tree.  
2. Created separate working copy `KURAL-OpenVerse-26`.  
3. Wired TEDA/ESI/ABRE/XRE/safety into pipeline.  
4. Added judge demo API + UI.  
5. Redesigned landing/transparency for credibility.  
6. Executed functional tests and prepared submission docs.

## 17. New Hackathon Enhancements

- Judge Demo Mode (four scenarios)  
- Emotional journey visualization for synthetic scenarios  
- Why-insight payload  
- AI Transparency page  
- Enhanced `/health` with inference mode and module list  
- Submission package scaffolding  

## 18. Actual Development Challenges

- Research modules existed but were disconnected from chat responses.  
- Landing claimed SHAP incorrectly.  
- RoBERTa-large CPU latency and memory constrain free hosting.  
- `kural_roberta_7d` regression weight directory referenced in older notes was not present; active classifier is RoBERTa-large 7-class with 7D mapping.

## 19. Solutions Implemented

Pipeline integration, honest UX copy, demo scenarios with synthetic labels, local-file persistence default for reliable demos, documentation distinguishing previously reported metrics from local eval artifacts.

## 20. Testing and Evaluation

See `docs/Testing_Summary.md`. Key live results (30 Dec 2026):

| Scenario | Result |
|----------|--------|
| Examination Stress | emotion=`anxiety`, confidence≈0.60, live RoBERTa |
| Progressive Exhaustion | `synthetic=true`, TEDA ok, ESI Low Stability, ABRE VERY HIGH |
| Academic Confusion | emotion=`confusion`, confidence≈0.82 |

## 21. Verified / Previously Reported Performance

| Metric | Value | Label |
|--------|-------|-------|
| Emotion accuracy | 65.13% | Previously reported |
| Macro F1 | 60.78% | Previously reported |
| Weighted F1 | 65.31% | Previously reported |
| 7D tolerance (±0.15) | 89.18% | Regression agreement — not classification accuracy |
| 7D RMSE | 0.0944 | Previously reported |
| 7D R² | 0.5098 | Previously reported |

Not clinical validation.

## 22. Application Screenshots

Capture into `docs/screenshots/` and `OpenVerse_26_Final_Submission/Project_Screenshots/` after the demo walkthrough.

## 23. Responsible AI and Privacy

Consent/login flows preserved · local store default · crisis safety pathway · disclaimers · no real student chats in public materials.

## 24. Social Impact

Supports earlier emotional awareness and practical academic recovery actions during high-pressure study periods.

## 25. Feasibility and Scalability

Runs locally without paid infrastructure. Public free hosting may require a clearly labeled lightweight mode if RoBERTa-large cannot fit.

## 26. Limitations

Latency on CPU · weaker previously reported classes (Optimism/Neutral) · history-dependent TEDA/ESI · non-clinical scope.

## 27. Future Scope

Better calibration UX, privacy-preserving institutional views, lighter inference variants, multilingual support — without overstating clinical claims.

## 28. Team Contributions

Proposed allocation (update to match actual commits):

| Member | Focus |
|--------|-------|
| Neela Rathnam K U | AI/backend, model verification, algorithm integration |
| Nashifa N | Frontend/UI, visualization, report polish |
| Tharunmithran S K | Testing, deployment notes, documentation |

## 29. Conclusion

KURAL demonstrates that student wellbeing support can be technically deep, explainable, and responsible — without becoming a generic chatbot or a false diagnostic system.

**Because academic success should never come at the cost of mental wellbeing.**

## 30. References

- Existing KURAL research reports and evaluation notes in the original project  
- Hugging Face Transformers / RoBERTa literature  
- OpenVerse ’26 organizer requirements (demo under 3 minutes; AI usage disclosed)

---

**PDF note:** Export this Markdown to PDF using Word, Pandoc, or another tool when available (`docs/KURAL_Final_Report.pdf`). Do not invent a PDF if the export tool is unavailable.
