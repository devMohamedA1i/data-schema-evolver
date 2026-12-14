import json

from data_schema_evolver import diff_schemas, normalize_schema
from data_schema_evolver.cli import main

OLD = {
    "fields": [
        {"name": "id", "type": "int", "required": True},
        {"name": "email", "type": "string", "required": True},
    ]
}


def test_additive_is_safe():
    new = {"fields": OLD["fields"] + [{"name": "nick", "type": "string"}]}
    report = diff_schemas(OLD, new)
    assert report["ok"] is True
    assert report["additive_count"] == 1


def test_breaking_changes():
    new = {
        "fields": [
            {"name": "id", "type": "string", "required": True},
            {"name": "country", "type": "string", "required": True},
        ]
    }
    report = diff_schemas(OLD, new)
    kinds = {c["change"] for c in report["changes"]}
    assert report["ok"] is False
    assert {"type_changed", "removed_field", "added_required_field"} <= kinds


def test_json_schema_input():
    schema = {
        "type": "object",
        "required": ["id"],
        "properties": {"id": {"type": "int"}, "x": {"type": "string"}},
    }
    fields = normalize_schema(schema)
    assert fields["id"]["required"] is True
    assert fields["x"]["required"] is False


def test_cli(tmp_path, capsys):
    old_p = tmp_path / "old.json"
    new_p = tmp_path / "new.json"
    old_p.write_text(json.dumps(OLD))
    new_p.write_text(json.dumps({"fields": [{"name": "id", "type": "int", "required": True}]}))
    assert main([str(old_p), str(new_p), "--format", "json", "--fail-on-breaking"]) == 1
    assert '"breaking_count"' in capsys.readouterr().out
