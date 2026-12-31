"""
Deploy KURAL RoBERTa-large weights and FastAPI backend to Hugging Face (free tier).

Prerequisites:
    hf auth login    (or set HF_TOKEN env var with write permission)

Usage:
    python scripts/deploy_hf_space.py
    python scripts/deploy_hf_space.py --model-repo <user>/kural-roberta-7class --space-repo <user>/kural-api
"""
from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import tempfile

from huggingface_hub import HfApi

ROOT = Path(r"D:\KURAL-OpenVerse-26")
MODEL_DIR = ROOT / "model" / "kural-roberta"
INFERENCE_FILES = [
    "config.json",
    "model.safetensors",
    "tokenizer.json",
    "tokenizer_config.json",
    "special_tokens_map.json",
    "vocab.json",
    "merges.txt",
    "calibration.json",
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Deploy KURAL model + FastAPI backend to HF Spaces")
    parser.add_argument("--model-repo", default="", help="HF model repo id (default: <username>/kural-roberta-7class)")
    parser.add_argument("--space-repo", default="", help="HF Space repo id (default: <username>/kural-api)")
    parser.add_argument("--skip-model-upload", action="store_true")
    parser.add_argument("--private-model", action="store_true")
    parser.add_argument("--cors-origins", default="http://localhost:5173,http://127.0.0.1:5173")
    args = parser.parse_args()

    api = HfApi()
    me = api.whoami()
    username = me["name"]
    model_repo = args.model_repo or f"{username}/kural-roberta-7class"
    space_repo = args.space_repo or f"{username}/kural-api"

    print(f"[Deploy] Authenticated as: {username}")
    print(f"[Deploy] Model repo:       {model_repo}")
    print(f"[Deploy] Space repo:       {space_repo}")

    if not args.skip_model_upload:
        api.create_repo(repo_id=model_repo, repo_type="model", private=args.private_model, exist_ok=True)
        for fname in INFERENCE_FILES:
            fpath = MODEL_DIR / fname
            if fpath.is_file():
                print(f"[Upload model] {fname} ({fpath.stat().st_size / 1e6:.1f} MB)")
                api.upload_file(
                    path_or_fileobj=str(fpath),
                    path_in_repo=fname,
                    repo_id=model_repo,
                    repo_type="model",
                )
        print(f"[Deploy] Model uploaded → https://huggingface.co/{model_repo}")

    api.create_repo(
        repo_id=space_repo,
        repo_type="space",
        space_sdk="docker",
        private=False,
        exist_ok=True,
    )

    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        shutil.copy2(ROOT / "hf_space" / "Dockerfile", stage / "Dockerfile")
        shutil.copy2(ROOT / "hf_space" / "README.md", stage / "README.md")
        shutil.copy2(ROOT / "hf_space" / "requirements.docker.txt", stage / "requirements.docker.txt")
        shutil.copytree(ROOT / "backend" / "app", stage / "backend" / "app", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

        api.upload_folder(
            folder_path=str(stage),
            repo_id=space_repo,
            repo_type="space",
            commit_message="Deploy KURAL OpenVerse 26 FastAPI backend (Docker CPU)",
        )

    api.add_space_variable(repo_id=space_repo, key="KURAL_ROBERTA_MODEL_ID", value=model_repo)
    api.add_space_variable(repo_id=space_repo, key="KURAL_USE_SUPABASE", value="0")
    api.add_space_variable(repo_id=space_repo, key="CORS_ORIGINS", value=args.cors_origins)
    api.add_space_variable(repo_id=space_repo, key="CORS_ORIGIN_REGEX", value=r"^https://.*\.vercel\.app$")

    subdomain = space_repo.replace("/", "-").replace("_", "-").lower()
    print(f"[Deploy] Space uploaded → https://huggingface.co/spaces/{space_repo}")
    print(f"[Deploy] Expected public API URL → https://{subdomain}.hf.space")
    print(f"[Deploy] Health endpoint → https://{subdomain}.hf.space/health")


if __name__ == "__main__":
    main()
