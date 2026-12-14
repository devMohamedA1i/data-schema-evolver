# data-schema-evolver

Detects additive versus breaking schema changes across JSON, CSV, and Parquet-style dataset schemas before they reach consumers. Written in Python for data pipelines, data quality, and analytics, it runs locally and its test suite is fully testable offline.

## Problem

Schema changes break downstream jobs silently: a newly required field or a changed type fails at runtime, while additive optional fields are safe. This tool classifies every change so CI can gate on breaking diffs only.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Write old and new schema JSON files (a `fields` list or JSON-Schema `properties`), then diff:

```bash
data-schema-evolver old.json new.json
```

3. Fail CI on breaking changes:

```bash
data-schema-evolver old.json new.json --format json --fail-on-breaking
```

## Architecture

Schemas normalize to name/type/required maps from `fields` lists, JSON-Schema properties, or plain mappings. The diff emits added/removed fields, type changes, and required-flag flips, each classified breaking or additive with a reason.

## Usage

```python
from data_schema_evolver import diff_schemas

report = diff_schemas(old_schema, new_schema)
print(report["breaking_count"], report["changes"])
```

CLI flags: positional `old` and `new` schema files, `--format {text,json}`, and `--fail-on-breaking` (exit `1` on breaking changes).

## License

Apache-2.0. See [LICENSE](LICENSE).
