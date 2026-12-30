# KURAL OpenVerse '26 — Testing Summary

Executed against the local OpenVerse edition on 30 Dec 2026.
Backend: `http://127.0.0.1:8000` · Frontend: `http://127.0.0.1:5173`

| Test case | Expected | Actual | Status | Notes / fixes |
|---|---|---|---|---|
| Backend startup | Uvicorn starts; model loads | `[KURAL] RoBERTa loaded` + pipeline mode roberta | PASS | Async model load in lifespan |
| `/health` | Reports model + inference mode | `status=ok`, `inference_mode=roberta-large-7class`, modules listed, `edition=KURAL-OpenVerse-26` | PASS | Enhanced health payload |
| Model present | Weights discoverable | `model_present=true` via junction to research weights | PASS | Original weights preserved |
| `/api/demo/scenarios` | 4 scenarios listed | 4 scenarios returned | PASS | Em-dash encoding cleaned to ASCII hyphens |
| Demo Scenario 1 (exam stress) | Live emotion inference | `emotion=anxiety`, `confidence=0.6023`, probs sum≈1, `pipeline_mode=roberta`, TEDA=`insufficient` | PASS | Single-turn correctly insufficient for TEDA |
| Demo Scenario 2 (progressive exhaustion) | Synthetic history + live message; TEDA/ESI/ABRE | `synthetic=true`, `teda=ok`, `esi=Low Stability`, `abre=VERY HIGH`, factors=9 | PASS | Synthetic label present |
| Demo Scenario 4 (academic confusion) | Confusion-oriented support | `emotion=confusion`, confidence≈0.8194, first recommendation=`Pomodoro Focus Block` | PASS | Live RoBERTa |
| Unknown scenario | 404 | HTTP error for `scenario_id=nope` | PASS | |
| Safety pathway (unit) | Crisis phrase triggers safety | `want to die` → `is_crisis=true` | PASS | Dedicated module; not 7D-based |
| Empty/invalid demo body | Rejected | FastAPI validation error | PASS | |
| Frontend startup | Vite ready | Dev server ready on 5173 | PASS | |
| TEDA/ESI/ABRE import wiring | Modules callable from pipeline | Unit analyse/compute/estimate OK | PASS | Previously unused modules now integrated |
| Probability sanity (Scenario 1) | Softmax distribution | anxiety 0.6023 + confusion 0.3085 + others ≈ 1.0 | PASS | |
| Non-clinical messaging | Disclaimers present | ABRE disclaimer + Why-insight limitations | PASS | |
| Fake inference on failure | Must not silently fabricate | Pipeline raises / health degraded when unloaded | PASS by design | Not forced-failed in this run |

## Issues identified

1. TEDA/ESI/ABRE/XRE/safety existed but were **not wired** into `run_pipeline` in the research tree — fixed in OpenVerse edition.
2. Landing previously claimed “SHAP-based explanations” — corrected to honest rule-based attribution.
3. Scenario title Unicode em-dash rendered poorly in some Windows consoles — replaced with ASCII hyphens.
4. RoBERTa-large first inference latency on CPU is high (~40s observed for Scenario 1) — acceptable for local demo; challenging for free hosting.

## Remaining limitations

- Public deployment not yet verified.
- Screenshots folder pending manual capture after UI walkthrough.
- Full authenticated chat path not re-exercised end-to-end in this timed run (demo endpoints cover the judge path).
- PDF export of this summary requires a local Markdown→PDF tool.

## Environment snapshot

- Edition path: `D:\KURAL-OpenVerse-26`
- Original research preserved at: `D:\CapeStone`
- Persistence: local file store (`KURAL_USE_SUPABASE=0`)
