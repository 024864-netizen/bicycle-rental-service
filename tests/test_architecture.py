
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_api_routes_do_not_import_sqlalchemy():
    api_files = (ROOT / "app" / "api").rglob("*.py")

    for file in api_files:
        if file.name == "deps.py":
            continue

        content = file.read_text(encoding="utf-8")
        assert "import sqlalchemy" not in content, file
        assert "from sqlalchemy" not in content, file


def test_services_and_repos_do_not_import_fastapi():
    folders = [
        ROOT / "app" / "services",
        ROOT / "app" / "repos",
    ]

    for folder in folders:
        for file in folder.rglob("*.py"):
            content = file.read_text(encoding="utf-8")
            assert "import fastapi" not in content, file
            assert "from fastapi" not in content, file
