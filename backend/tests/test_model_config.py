from app.config import PROJECT_ROOT, Settings

def test_roberta_path_resolves_relative_to_project_root():
    settings = Settings(roberta_model_path="model/kural-roberta")

    assert settings.roberta_path == (PROJECT_ROOT / "model" / "kural-roberta").resolve()
