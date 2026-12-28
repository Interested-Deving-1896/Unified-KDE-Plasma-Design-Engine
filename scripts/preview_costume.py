#!/usr/bin/env python3
"""Render a safe, non-mutating plan from a constrained costume JSON document.

This tool never installs packages, edits files, contacts repositories, invokes hooks,
or applies a costume. It only validates and prints a human-readable plan.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

LIST_FIELDS = (
    "packages_add", "packages_remove", "repositories_add", "repositories_remove",
    "files_write", "files_remove",
)


def build_plan(document: object) -> list[str]:
    if not isinstance(document, dict):
        raise ValueError("costume document must be a JSON object")
    if document.get("schema_version") != 1:
        raise ValueError("schema_version must be 1")
    if document.get("hooks"):
        raise ValueError("hooks are not accepted by the safe preview planner")
    plan: list[str] = []
    for field in LIST_FIELDS:
        values = document.get(field, [])
        if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
            raise ValueError(f"{field} must be a list of non-empty strings")
        for value in values:
            plan.append(f"{field}: {value}")
    return plan


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("costume", type=Path, help="JSON costume description")
    args = parser.parse_args()
    try:
        with args.costume.open(encoding="utf-8") as stream:
            document = json.load(stream)
        plan = build_plan(document)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print("PREVIEW ONLY — no system, package, repository, or user files were changed.")
    if not plan:
        print("No declared changes.")
    else:
        for item in plan:
            print(f"- {item}")
    print("This plan is descriptive only; it does not verify package availability or path safety.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
