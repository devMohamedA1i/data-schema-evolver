"""Schema evolution diffing: additive (safe) vs breaking changes."""

from __future__ import annotations


def normalize_schema(schema):
    """Accept {fields:[...]}, JSON-Schema properties, or {name:type} mappings."""
    fields = {}
    if isinstance(schema, dict) and "fields" in schema:
        items = schema["fields"]
    elif isinstance(schema, dict) and "properties" in schema:
        required = set(schema.get("required") or [])
        for name, spec in (schema.get("properties") or {}).items():
            spec = spec or {}
            fields[name] = {
                "type": str(spec.get("type", "any")),
                "required": name in required or bool(spec.get("required")),
            }
        return fields
    elif isinstance(schema, dict):
        items = [{"name": k, "type": v} for k, v in schema.items()]
    else:
        items = list(schema or [])
    for item in items:
        if isinstance(item, str):
            fields[item] = {"type": "any", "required": False}
        else:
            fields[str(item.get("name"))] = {
                "type": str(item.get("type", "any")),
                "required": bool(item.get("required", False)),
            }
    return fields


def diff_schemas(old, new):
    old_fields = normalize_schema(old)
    new_fields = normalize_schema(new)
    changes = []

    def add(kind, field, breaking, detail):
        changes.append({"change": kind, "field": field, "breaking": breaking, "detail": detail})

    for name in sorted(set(new_fields) - set(old_fields)):
        if new_fields[name]["required"]:
            add("added_required_field", name, True, "new required field breaks producers")
        else:
            add("added_optional_field", name, False, "additive optional field")
    for name in sorted(set(old_fields) - set(new_fields)):
        add("removed_field", name, True, "field removed from schema")
    for name in sorted(set(old_fields) & set(new_fields)):
        before, after = old_fields[name], new_fields[name]
        if before["type"] != after["type"]:
            add("type_changed", name, True, f"{before['type']} -> {after['type']}")
        if after["required"] and not before["required"]:
            add("became_required", name, True, "field became required")
        elif before["required"] and not after["required"]:
            add("became_optional", name, False, "field became optional")
    breaking = [c for c in changes if c["breaking"]]
    return {
        "ok": not breaking,
        "breaking_count": len(breaking),
        "additive_count": len(changes) - len(breaking),
        "changes": changes,
    }
