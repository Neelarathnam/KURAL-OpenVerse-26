# KURAL OpenVerse 26 — Testing Summary

Retest date: 30 Dec 2026. Backend http://127.0.0.1:8000 · Frontend http://127.0.0.1:5173

| Test case | Expected | Observed | Status | Notes |
|---|---|---|---|---|
| /health | ok + roberta-large | status=ok, inference_mode=roberta-large-7class | PASS | |
| exam_stress | Live anxiety inference | anxiety conf=0.6023 synthetic=False teda=insufficient abre=LOW 33490ms | PASS | Timeout retest OK |
| progressive_exhaustion | Synthetic + TEDA/ESI/ABRE | sadness conf=0.9029 synthetic=True teda=ok esi=Low Stability abre=VERY HIGH 16904ms | PASS | |
| recovery | Improving synthetic pattern | optimism conf=0.4986 synthetic=True teda=ok esi=Low Stability abre=LOW 14730ms | PASS | Implemented |
| academic_confusion | Confusion recognition | confusion conf=0.8194 abre=MODERATE 9952ms | PASS | |
| unknown scenario | 404 | HTTP 404 | PASS | |
| Safety unit | Crisis pathway | want to die -> is_crisis | PASS | |

## Limitations
| T-08 | Frontend prod build | Clean `dist/`, zero localhost | `vite build` passed (8.79s) | PASS |
| T-09 | Public cloud deploy | HF Space + Vercel live | Pending Hugging Face & Vercel auth | BLOCKED |
