# 🚀 KURAL — Quick Start Guide

## Your Model is Ready!

✅ **Model Trained:** roberta-base 7D regression (498.6 MB)  
✅ **Pipeline Updated:** Handles regression output automatically  
✅ **Integration Complete:** Ready to use immediately  

---

## Start the Project (3 Steps)

### 1. Start Backend
```bash
cd E:\CapeStone\backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Watch for:** `[KURAL] RoBERTa loaded from ...` ✅

### 2. Start Frontend
```bash
cd E:\CapeStone\kural
npm run dev
```

**Open:** http://localhost:5173

### 3. Test Chat
- Login (student@test.com / password123)
- Send: "I'm so stressed about my exams"
- Verify: 7D vector displays + burnout prediction

---

## What Your Model Does

**Input:** Student text message

**Output:** 7 continuous scores (0.0–1.0):

| Dimension | Example (stressed) |
|-----------|-------------------|
| Stress | 0.82 ⚠️ |
| Anxiety | 0.61 ⚠️ |
| Depressive Affect | 0.35 |
| Positive Affect | 0.18 ⬇️ |
| Cognitive Clarity | 0.32 ⬇️ |
| Social Connectedness | 0.25 ⬇️ |
| Motivation | 0.28 ⬇️ |

→ Burnout Score: 58% (Moderate risk)

---

## Key Files Modified

- ✅ `backend/app/pipeline.py` — Added regression support
- ✅ `backend/.env` — Model path configured
- ✅ Model files — All present and valid

---

## Read More

- **Full Integration Guide:** `INTEGRATION_COMPLETE.md`
- **Model Analysis:** `MODEL_ANALYSIS.md`

---

**Status:** 🟢 Production Ready
