from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_core_directories_exist():
    for d in ["services", "pipelines", "infra", "deploy", "docs/adr"]:
        assert (ROOT / d).is_dir(), f"missing {d}"


def test_data_is_gitignored():
    gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert "data/" in gitignore
