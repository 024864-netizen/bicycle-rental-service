
import json
from pathlib import Path

import pytest

from app.main import app
from app.schemas.auth import RefreshRequest, UserRegister
from app.schemas.bicycle import (
    BicycleCreate,
    BicycleQuery,
    BicycleUpdate,
)
from app.schemas.customer import CustomerCreate, CustomerUpdate
from app.schemas.rental import RentalCreate, RentalUpdate


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = PROJECT_ROOT / "spec.json"


EXAMPLE_MODELS = [
    BicycleCreate,
    BicycleUpdate,
    BicycleQuery,
    CustomerCreate,
    CustomerUpdate,
    RentalCreate,
    RentalUpdate,
    UserRegister,
    RefreshRequest,
]


def test_openapi_spec_matches_snapshot():
    expected = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    actual = app.openapi()

    assert actual == expected


@pytest.mark.parametrize("model", EXAMPLE_MODELS)
def test_schema_examples_are_valid(model):
    schema_extra = model.model_config.get("json_schema_extra", {})
    examples = schema_extra.get("examples", [])

    assert examples, f"{model.__name__} has no examples"

    for example in examples:
        model.model_validate(example)
