
import json
from pathlib import Path

from app.main import app


SNAPSHOT = Path(__file__).parent / "snapshots" / "openapi.json"

# Службові маршрути, які навмисно виключені з OpenAPI.
INTENTIONALLY_EXCLUDED_PATHS = {"/health"}


def resolve_schema(schema, components):
    if "$ref" in schema:
        name = schema["$ref"].split("/")[-1]
        return components.get(name, {})
    return schema


def test_openapi_backward_compatibility():
    old = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    new = app.openapi()

    old_components = old.get("components", {}).get("schemas", {})
    new_components = new.get("components", {}).get("schemas", {})

    for path, methods in old["paths"].items():
        if path in INTENTIONALLY_EXCLUDED_PATHS:
            assert path not in new["paths"], (
                f"Path {path} should remain excluded from OpenAPI"
            )
            continue

        assert path in new["paths"], f"Removed path: {path}"

        for method, old_operation in methods.items():
            if method not in new["paths"][path]:
                continue

            new_operation = new["paths"][path][method]

            old_params = {
                (p["name"], p["in"]): p
                for p in old_operation.get("parameters", [])
            }
            new_params = {
                (p["name"], p["in"]): p
                for p in new_operation.get("parameters", [])
            }

            for key, old_param in old_params.items():
                assert key in new_params, f"Removed parameter: {path} {key}"
                assert (
                    old_param.get("schema", {}).get("type")
                    == new_params[key].get("schema", {}).get("type")
                ), f"Changed parameter type: {path} {key}"

            for status, old_response in old_operation.get("responses", {}).items():
                assert status in new_operation.get("responses", {}), (
                    f"Removed response {status}: {path}"
                )

                old_content = old_response.get("content", {})
                new_content = new_operation["responses"][status].get("content", {})

                for media_type, old_media in old_content.items():
                    if media_type not in new_content:
                        continue

                    old_schema = resolve_schema(
                        old_media.get("schema", {}), old_components
                    )
                    new_schema = resolve_schema(
                        new_content[media_type].get("schema", {}), new_components
                    )

                    old_properties = old_schema.get("properties", {})
                    new_properties = new_schema.get("properties", {})

                    for name, old_property in old_properties.items():
                        assert name in new_properties, (
                            f"Removed response field {name}: {path}"
                        )
                        assert (
                            old_property.get("type")
                            == new_properties[name].get("type")
                        ), f"Changed type of {name}: {path}"

                    old_required = set(old_schema.get("required", []))
                    new_required = set(new_schema.get("required", []))

                    added_required = new_required - old_required
                    assert not added_required, (
                        f"New required fields {added_required}: {path}"
                    )
