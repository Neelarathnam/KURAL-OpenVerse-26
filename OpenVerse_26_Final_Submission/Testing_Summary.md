# KURAL OpenVerse '26 — Testing Summary

Verified date: 31 Dec 2026 · Backend: `http://127.0.0.1:8000` · Frontend: `http://127.0.0.1:5173`

| Test ID | Test case | Expected | Observed | Status |
|---|---|---|---|---|
| T-01 | `GET /health` | ok + roberta-large | `status=ok`, `inference_mode=roberta-large-7class`, `modules=[TEDA,ESI,ABRE,XRE,safety]` | PASS |
| T-02 | `exam_stress` | Live anxiety inference | `anxiety` conf=0.6023, `synthetic=False`, `abre=LOW`, 33.5s | PASS |
| T-03 | `progressive_exhaustion` | Synthetic + TEDA/ESI/ABRE | `sadness` conf=0.9029, `synthetic=True`, TEDA ok, ESI Low Stability, ABRE VERY HIGH, 16.9s | PASS |
| T-04 | `recovery` | Improving synthetic trajectory | `optimism` conf=0.4986, `synthetic=True`, TEDA ok, ABRE LOW, 14.7s | PASS |
| T-05 | `academic_confusion` | Confusion + decomposition | `confusion` conf=0.8194, `synthetic=False`, `abre=MODERATE`, 10.0s | PASS |
| T-06 | Unknown scenario | HTTP 404 | HTTP 404 | PASS |
| T-07 | Crisis safety unit | Crisis override | Crisis phrasing triggers `is_crisis=True` | PASS |
| T-08 | Frontend prod build | Clean `dist/`, zero localhost | `vite build` passed (8.79s), zero localhost/placeholder leaks | PASS |
| T-09 | CORS regex config | Allow Vercel origins | `CORS_ORIGIN_REGEX=^https://.*\.vercel\.app$` | PASS |
| T-10 | Public cloud deploy | HF Space + Vercel live | Pending Hugging Face & Vercel user authentication | BLOCKED |

## Notes & Limitations
- RoBERTa-large CPU inference takes ~10–35s per request; route handlers (`run_demo`, `chat`) run synchronously in FastAPI worker threads so `/health` remains responsive.
- Multi-session histories in Scenarios 2 and 3 are explicitly labeled as synthetic demonstration data paired with live inference on the current message.
