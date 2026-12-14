"""CLI for data-schema-evolver."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import diff_schemas


def build_parser():
    p = argparse.ArgumentParser(
        prog="data-schema-evolver",
        description="Diff dataset schemas and classify breaking changes.",
    )
    p.add_argument("old", type=Path, help="old schema JSON file")
    p.add_argument("new", type=Path, help="new schema JSON file")
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--fail-on-breaking", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        old = json.loads(args.old.read_text(encoding="utf-8"))
        new = json.loads(args.new.read_text(encoding="utf-8"))
        report = diff_schemas(old, new)
        if args.format == "json":
            print(json.dumps(report, indent=2))
        else:
            for change in report["changes"]:
                tag = "BREAKING" if change["breaking"] else "additive"
                print(f"{tag} {change['change']} {change['field']}: {change['detail']}")
            print(f"breaking={report['breaking_count']} additive={report['additive_count']}")
        return 1 if args.fail_on_breaking and not report["ok"] else 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
