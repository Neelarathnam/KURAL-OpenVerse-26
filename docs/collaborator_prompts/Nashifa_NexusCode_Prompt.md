# NexusCode Prompt — Nashifa N (Mohammadnashifa)

Clone and contribute on **your own GitHub account** (`Mohammadnashifa`). Do not use anyone else's credentials.

```bash
git clone https://github.com/Neelarathnam/KURAL-OpenVerse-26.git
cd KURAL-OpenVerse-26
git checkout main
git pull
git checkout feature/frontend-ui
```

Configure Git with **your** identity:

```bash
git config user.name "Mohammadnashifa"
git config user.email "<your-github-email>"
```

## Tasks (genuine frontend/docs work)

1. Capture/replace screenshots under `OpenVerse_26_Final_Submission/Project_Screenshots/` if needed.
2. Small polish in `kural/src/pages/DemoMode.jsx` or `Landing.jsx` (spacing/copy only — no new features).
3. Update `README.md` screenshot section with real filenames.
4. Local test: `npm run dev` and open `/demo`.

```bash
git add kural/src OpenVerse_26_Final_Submission/Project_Screenshots README.md
git commit -m "Polish frontend demo UI and add application screenshots"
git push -u origin feature/frontend-ui
gh pr create --base main --head feature/frontend-ui --title "Frontend UI and screenshots" --body "Genuine frontend contribution by Nashifa N."
```

Save NexusCode screenshots to `docs/NexusCode_Development_Evidence/nashifa/`.
