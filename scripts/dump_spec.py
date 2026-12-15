
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.main import app


spec = app.openapi()

(PROJECT_ROOT / "spec.json").write_text(
    json.dumps(
        spec,
        indent=2,
        ensure_ascii=False,
        sort_keys=True,
    ),
    encoding="utf-8",
)

print("OpenAPI specification saved to spec.json")
