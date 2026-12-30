"""
Verify Supabase credentials and apply a quick connectivity + schema check.

Usage:
    cd e:\\CapeStone\\backend
    python scripts\\verify_supabase.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.config import get_settings


def main() -> int:
    get_settings.cache_clear()
    s = get_settings()
    print("SUPABASE_URL     =", s.supabase_url or "(missing)")
    print("KURAL_USE_SUPABASE =", s.use_supabase)
    print("KEY PREFIX       =", (s.supabase_key or "")[:12] or "(missing)")

    if not s.supabase_url or not s.supabase_key:
        print("\nERROR: Set SUPABASE_URL and SUPABASE_KEY in backend/.env")
        return 1

    from supabase import create_client

    client = create_client(s.supabase_url, s.supabase_key)

    try:
        res = client.table("profiles").select("id,email,role").limit(5).execute()
        print("\nConnected. profiles rows:", len(res.data or []))
        for row in res.data or []:
            print(" -", row.get("email"), row.get("id"), row.get("role"))
    except Exception as exc:
        print("\nFAILED reading profiles:", exc)
        return 1

    # Probe password_hash column
    try:
        client.table("profiles").select("password_hash").limit(1).execute()
        print("password_hash column: OK")
    except Exception:
        print("password_hash column: MISSING")
        print(
            "\n>>> Run database/fix_supabase_for_kural.sql in the Supabase SQL Editor:\n"
            f"    https://supabase.com/dashboard/project/{_project_ref(s.supabase_url)}/sql/new\n"
        )
        return 2

    # Seed demo profiles via backend helper
    from app.auth import ensure_demo_profiles

    ensure_demo_profiles()
    print("\nSupabase is ready for KURAL.")
    return 0


def _project_ref(url: str) -> str:
    # https://xxxxx.supabase.co -> xxxxx
    host = url.replace("https://", "").replace("http://", "").split("/")[0]
    return host.split(".")[0]


if __name__ == "__main__":
    raise SystemExit(main())
