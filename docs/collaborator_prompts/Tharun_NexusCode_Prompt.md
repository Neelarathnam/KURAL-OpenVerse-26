# NexusCode Prompt — Tharunmithran S K (tharunmithran)

Use **your own** GitHub account (`tharunmithran`) and email.

```bash
git clone https://github.com/Neelarathnam/KURAL-OpenVerse-26.git
cd KURAL-OpenVerse-26
git checkout main && git pull
git checkout feature/testing-deployment
git config user.name "tharunmithran"
git config user.email "<your-github-email>"
```

## Tasks

1. Re-run `/health` and `/api/demo/run` for `exam_stress` and `progressive_exhaustion`; append results to `docs/TESTING_SUMMARY.md`.
2. Confirm `docs/DEPLOYMENT_GUIDE.md` matches actual local/public status.
3. Ensure `OpenVerse_26_Final_Submission/Submission_Links.txt` has correct GitHub URL.

```bash
git add docs/TESTING_SUMMARY.md docs/DEPLOYMENT_GUIDE.md OpenVerse_26_Final_Submission
git commit -m "Verify integration tests and update deployment/submission docs"
git push -u origin feature/testing-deployment
gh pr create --base main --head feature/testing-deployment --title "Testing and deployment verification" --body "Genuine testing contribution by Tharunmithran S K."
```

Save NexusCode evidence under `docs/NexusCode_Development_Evidence/tharun/`.
