# NexusCode Prompt — Neela Rathnam K U (Neelarathnam)

You already own the repo. For a clean contributor trail on `feature/ai-backend`:

```bash
cd D:\KURAL-OpenVerse-26
git checkout feature/ai-backend
git merge main
git config user.name "neelarathnam"
git config user.email "neelureji12@gmail.com"
```

## Small genuine task

1. Confirm `/health` reports `edition=KURAL-OpenVerse-26` and modules include TEDA/ESI/ABRE.
2. Add a one-line note in `docs/TESTING_SUMMARY.md` under Neela verification with date/time of local health check.
3. Commit and PR:

```bash
git add docs/TESTING_SUMMARY.md
git commit -m "Verify RoBERTa health endpoint and explainability modules"
git push -u origin feature/ai-backend
gh pr create --base main --head feature/ai-backend --title "AI backend verification" --body "Genuine AI/backend verification by Neela Rathnam K U."
```

Do not add Co-authored-by agent trailers. Only ThinkInnov member authorship.
