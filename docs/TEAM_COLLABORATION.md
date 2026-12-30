# Team Collaboration — ThinkInnov · KURAL-OpenVerse-26

| Member | GitHub | Branch | Focus |
|--------|--------|--------|-------|
| Neela Rathnam K U | Neelarathnam | `feature/ai-backend` | AI/backend, model verification, explainability |
| Nashifa N | Mohammadnashifa | `feature/frontend-ui` | Frontend, UI/UX, documentation |
| Tharunmithran S K | tharunmithran | `feature/testing-deployment` | Testing, integration, deployment |

Repository: https://github.com/Neelarathnam/KURAL-OpenVerse-26  
Each member must use **their own** GitHub account. Do not fabricate commits.

---

## Clone (all members)

```bash
git clone https://github.com/Neelarathnam/KURAL-OpenVerse-26.git
cd KURAL-OpenVerse-26
git checkout main
git pull origin main
```

Obtain RoBERTa weights securely (not in Git). Place under `model/kural-roberta/`. Copy `backend/.env.example` to `backend/.env`.

---

## Neelarathnam — feature/ai-backend

```bash
git checkout -b feature/ai-backend
# edit backend/app/* (pipeline, demo, health, explainability)
git add backend/app
git commit -m "Improve AI backend integration and explainability"
git push -u origin feature/ai-backend
gh pr create --base main --head feature/ai-backend --title "AI backend improvements" --body "RoBERTa verification, TEDA/ESI/ABRE, explainability."
```

## Mohammadnashifa — feature/frontend-ui

```bash
git checkout -b feature/frontend-ui
# edit kural/src/pages/*, docs screenshots, README polish
git add kural/src docs
git commit -m "Polish frontend UI and demo visualizations"
git push -u origin feature/frontend-ui
gh pr create --base main --head feature/frontend-ui --title "Frontend UI polish" --body "Landing, demo mode, transparency, screenshots."
```

## tharunmithran — feature/testing-deployment

```bash
git checkout -b feature/testing-deployment
# edit docs/Testing_Summary.md, docs/DEPLOYMENT_GUIDE.md, OpenVerse_26_Final_Submission
git add docs OpenVerse_26_Final_Submission
git commit -m "Add testing results and deployment documentation"
git push -u origin feature/testing-deployment
gh pr create --base main --head feature/testing-deployment --title "Testing and deployment docs" --body "Functional tests, deployment guide, submission pack."
```

---

## Review and merge

```bash
gh pr checkout <PR_NUMBER>
# review
gh pr merge <PR_NUMBER> --merge
```

Only merge after human review. Never rewrite history to misrepresent prior research as new hackathon work.

---

## NexusCode notes

- Work in NexusCode for mandatory IDE evidence.
- Save genuine screenshots under `docs/NexusCode_Development_Evidence/`.
- Distinguish existing research (CapeStone) from OpenVerse enhancements.
