# Three-Member Collaboration Guide — KURAL-OpenVerse-26

Team ThinkInnov:

- Neela Rathnam K U → `feature/ai-backend`
- Nashifa N → `feature/frontend-ui`
- Tharunmithran S K → `feature/testing-deployment`

**Do not fabricate commits or identities.** Each member uses their own GitHub account.

**Remote GitHub repository creation requires explicit team approval.** Commands below assume the remote will be named `KURAL-OpenVerse-26` under your org/user once approved.

---

## 1. One-time: initialize local repo (already prepared on the lead machine)

```bash
cd D:\KURAL-OpenVerse-26
git init
git checkout -b main
git add .
git commit -m "Baseline import: KURAL OpenVerse '26 edition from existing research"
```

After approval to create the remote:

```bash
# Create empty GitHub repo named KURAL-OpenVerse-26 (via gh or web UI), then:
git remote add origin https://github.com/<ORG_OR_USER>/KURAL-OpenVerse-26.git
git push -u origin main
```

Invite the other two members as collaborators.

---

## 2. Each member: clone and branch

```bash
git clone https://github.com/<ORG_OR_USER>/KURAL-OpenVerse-26.git
cd KURAL-OpenVerse-26
git checkout main
git pull origin main
```

Neela:

```bash
git checkout -b feature/ai-backend
```

Nashifa:

```bash
git checkout -b feature/frontend-ui
```

Tharunmithran:

```bash
git checkout -b feature/testing-deployment
```

---

## 3. Daily workflow

```bash
# before starting
git checkout main
git pull origin main
git checkout feature/<your-branch>
git merge main   # or: git rebase main  (only if the team agrees)

# after work
git status
git add <files-you-changed>
git commit -m "Meaningful message describing why the change exists"
git push -u origin feature/<your-branch>
```

Then open a Pull Request into `main`. Review before merge.

---

## 4. Model weights

Do **not** commit `*.safetensors`, `*.pt`, `*.bin` model weights. Share model artifacts securely outside Git. Configure:

```env
KURAL_ROBERTA_MODEL_PATH=model/kural-roberta
```

---

## 5. Attribution reminder

This edition reuses existing KURAL research. New commits should reflect genuine OpenVerse enhancements and testing — not rewritten history that pretends prior research was created during the hackathon night.
