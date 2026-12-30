# KURAL Demo Script — Under 3 Minutes (2:50 target)

**Status:** Script and storyboard ready. Final `.mp4` is **not** claimed until actually recorded.

**Mode:** Screen recording of the working app + AI voice-over (allowed by organizer announcement).

---

## Voice-over script (AI-ready)

### 0:00–0:15 — Emotional hook
Students are told to push harder, sleep less, and keep performing. Academic pressure can quietly turn into exhaustion, anxiety, and isolation — often before anyone notices.

### 0:15–0:30 — Problem
Most wellbeing tools still rely on generic chatbots, static questionnaires, or single-label sentiment. They miss multidimensional emotional states and meaningful change across conversations.

### 0:30–0:45 — KURAL innovation
KURAL is an emotionally intelligent academic wellbeing companion. It combines RoBERTa-based emotion recognition, seven-dimensional emotional profiling, and longitudinal indicators — TEDA, ESI, and ABRE — with explainable, non-clinical support.

### 0:45–1:25 — Live application demonstration
Open Demo Mode. Run Scenario 1: Examination Stress.
Show the student message, detected emotion and confidence, probability distribution, seven-dimensional radar, “Why this insight?”, and a personalized academic support action.
Caption: LIVE ROBERTA INFERENCE

Exact input:
“I have three exams next week, and I feel overwhelmed because I haven't completed my preparation.”

### 1:25–2:05 — Core research innovation
Run Scenario 2: Progressive Academic Exhaustion.
Show the synthetic-history label, rising stress pattern, TEDA trends, ESI stability, ABRE risk factors, and recommendations.
Caption: SYNTHETIC HISTORICAL DATA — LABELED FOR DEMO
Emphasize: risk estimation, not diagnosis.

### 2:05–2:30 — Technical credibility
Open AI Transparency. Show RoBERTa-large methodology, previously reported metrics with honest labels, explainability method, responsible AI limits, and architecture overview.

### 2:30–2:50 — Social impact and conclusion
KURAL helps students notice emotional strain earlier and take practical academic recovery steps — while staying transparent about uncertainty and non-clinical boundaries.
Close on:
“Because academic success should never come at the cost of mental wellbeing.”
End card: Team ThinkInnov · OpenVerse ’26 · KURAL

---

## Scene-by-scene storyboard

| Time | Screen | Action | On-screen caption |
|---|---|---|---|
| 0:00 | Landing hero | Slow pan on KURAL brand + tagline | Protecting wellbeing before crisis |
| 0:15 | Landing problem/solution | Scroll briefly | Beyond generic chatbots |
| 0:30 | Innovation cards | Highlight 7D + TEDA/ESI/ABRE | Multidimensional + longitudinal |
| 0:45 | `/demo` | Click Scenario 1 | LIVE INFERENCE |
| 0:55 | Demo results | Emotion + confidence | Anxiety / confidence |
| 1:05 | Radar + probs | Hover briefly | 7D emotional profile |
| 1:15 | Why this insight + recs | Scroll | Explainable support |
| 1:25 | Scenario 2 | Click Progressive Exhaustion | SYNTHETIC HISTORY LABELED |
| 1:40 | TEDA/ESI/ABRE panels | Point to trends/factors | Drift · Stability · Risk estimate |
| 2:05 | `/ai-transparency` | Scroll metrics + limits | Previously reported results |
| 2:30 | Landing close / team line | Hold final frame | ThinkInnov · OpenVerse ’26 |

---

## Recording instructions

1. Start backend (`uvicorn`) and frontend (`npm run dev`). Confirm `/health` is `ok`.
2. Use 1920×1080 browser window; hide bookmarks bar.
3. Record with OS screen recorder or OBS.
4. Generate AI voice-over from the script above; mix under screen audio (mute notification sounds).
5. Export MP4 under **3:00**. Target **2:50**.
6. Save as `OpenVerse_26_Final_Submission/KURAL_Demo.mp4` only after real recording.

## Pages to open (in order)

1. `http://localhost:5173/`
2. `http://localhost:5173/demo` → Scenario 1 → Scenario 2
3. `http://localhost:5173/ai-transparency`
4. Return to landing for closing line
