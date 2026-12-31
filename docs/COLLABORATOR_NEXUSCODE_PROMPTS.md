# NexusCode Prompts for Collaborators (Genuine Commits Required)

Invites currently show as **pending acceptance** for Mohammadnashifa and tharunmithran.
Each person must accept the GitHub invite, then use **their own** GitHub account and email.

Repository: https://github.com/Neelarathnam/KURAL-OpenVerse-26

---

## Prompt for Mohammadnashifa (feature/frontend-ui)

```text
Clone https://github.com/Neelarathnam/KURAL-OpenVerse-26
Accept the collaborator invite if not already accepted.
Configure git user.name and user.email to YOUR GitHub identity (Mohammadnashifa).
Checkout feature/frontend-ui from origin.
Make a genuine frontend improvement: polish DemoMode loading copy OR add a short caption under the radar chart clarifying LIVE vs SYNTHETIC labels, OR refresh docs/screenshots README with capture checklist.
Run npm run build or npm run dev briefly to verify.
Commit with a meaningful message from your account.
Push feature/frontend-ui and open a PR into main.
Do not rewrite history. Do not use another person's credentials.
```

Commands:

```bash
git clone https://github.com/Neelarathnam/KURAL-OpenVerse-26.git
cd KURAL-OpenVerse-26
git checkout -B feature/frontend-ui origin/feature/frontend-ui
# edit kural/src/pages/DemoMode.jsx (small genuine UI polish)
git add kural/src/pages/DemoMode.jsx
git commit -m "Polish demo UI labels for live vs synthetic inference"
git push -u origin feature/frontend-ui
gh pr create --base main --head feature/frontend-ui --title "Frontend UI polish" --body "Genuine frontend contribution for OpenVerse demo clarity."
```

---

## Prompt for tharunmithran (feature/testing-deployment)

```text
Clone https://github.com/Neelarathnam/KURAL-OpenVerse-26
Accept the collaborator invite if not already accepted.
Configure git user.name and user.email to YOUR GitHub identity (tharunmithran).
Checkout feature/testing-deployment from origin.
Make a genuine contribution: append one verified local test note to docs/TESTING_SUMMARY.md OR tighten docs/DEPLOYMENT_GUIDE.md with the observed 10-35s CPU latency.
Commit, push, open PR into main.
Do not fabricate results. Do not use another person's credentials.
```

Commands:

```bash
git clone https://github.com/Neelarathnam/KURAL-OpenVerse-26.git
cd KURAL-OpenVerse-26
git checkout -B feature/testing-deployment origin/feature/testing-deployment
# edit docs/TESTING_SUMMARY.md or docs/DEPLOYMENT_GUIDE.md
git add docs/TESTING_SUMMARY.md docs/DEPLOYMENT_GUIDE.md
git commit -m "Document verified demo latency and deployment limits"
git push -u origin feature/testing-deployment
gh pr create --base main --head feature/testing-deployment --title "Testing and deployment notes" --body "Genuine testing/deployment contribution for OpenVerse."
```

---

## Neelarathnam (already on main)

After both PRs exist and pass review:

```bash
gh pr merge <PR_NUMBER> --merge
```

Use merge commits (not squash if authorship must remain visible per commit).
GitHub Contributors indexing may lag several minutes after merge.
