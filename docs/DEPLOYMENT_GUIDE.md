# Deployment Guide — KURAL OpenVerse '26

## Verified local demo (primary)

- Frontend: http://127.0.0.1:5173/demo  
- Health: http://127.0.0.1:8000/health → `roberta-large-7class`  
- Start: `D:\KURAL-OpenVerse-26\start_openverse.bat`

## Public deployment attempt (blocked)

| Check | Result |
|-------|--------|
| Hugging Face CLI | Not logged in (`hf auth whoami` → Not logged in) |
| RoBERTa-large weights | ~1.3GB; CPU inference 10–35s |
| Free tiny hosts | Unsuitable without GPU/RAM and auth |

**Public live demo URL:** not published. Judges should use the local demo or a recorded video of the working local app.

To retry later (requires team HF/Vercel login):

```bash
hf auth login
# then create a Space with adequate RAM, or deploy frontend to Vercel with VITE_API_URL pointing at a capable backend
```

Do not silently simulate RoBERTa outputs on a public site.
