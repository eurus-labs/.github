#!/usr/bin/env python3
"""Check that each default file is where GitHub reads it and can be parsed.

Usage: check_layout.py [ROOT]. Prints every problem and exits 1, or prints OK.
"""

import json
import re
import sys
from pathlib import Path

import yaml

FORMS = tuple(
    f".github/ISSUE_TEMPLATE/{name}.yml"
    for name in ("agent_task", "bug_report", "feature_request")
)
REQUIRED = FORMS + (
    ".github/workflows/ci.yml",
    ".github/workflows/commits.yml",
    "pull_request_template.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "profile/README.md",
    "renovate-config.json",
)
FIELD_TYPES = ("checkboxes", "dropdown", "input", "markdown", "textarea", "upload")


def check(root):
    """Return the list of problems found under root."""
    problems = [f"{path}: missing" for path in REQUIRED if not (root / path).is_file()]
    for folder in ("ISSUE_TEMPLATE", "workflows"):
        if (root / folder).is_dir():
            problems.append(f"{folder}/: GitHub reads it only from .github/{folder}/")

    renovate = root / "renovate-config.json"
    if renovate.is_file():
        try:
            json.loads(renovate.read_text(encoding="utf-8"))
        except ValueError as error:
            problems.append(f"renovate-config.json: not JSON: {error}")

    names = {}
    forms = root / ".github" / "ISSUE_TEMPLATE"
    for path in sorted(forms.glob("*.y*ml")):
        if path.stem == "config":  # the template chooser's settings, not a form
            continue
        label = path.relative_to(root).as_posix()
        if not path.is_file():
            problems.append(f"{label}: not a file")
            continue
        try:
            form = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (ValueError, yaml.YAMLError) as error:
            problems.append(f"{label}: not YAML: {error}")
            continue
        if not isinstance(form, dict):
            problems.append(f"{label}: not a form")
            continue
        for key in ("name", "description"):
            if not isinstance(form.get(key), str) or not form[key].strip():
                problems.append(f"{label}: no {key}")
        name = str(form.get("name"))
        if form.get("name") and name in names:
            problems.append(f"{label}: same name as {names[name]}")
        names.setdefault(name, label)
        body = form.get("body")
        if not isinstance(body, list) or not body:
            problems.append(f"{label}: no body")
            continue
        ids = set()
        for item in body:
            if not isinstance(item, dict):
                problems.append(f"{label}: a body item is not a field")
                continue
            kind = item.get("type")
            if kind not in FIELD_TYPES:
                problems.append(f"{label}: unknown field type: {kind}")
            attributes = item.get("attributes")
            text = attributes.get("label") if isinstance(attributes, dict) else None
            if kind != "markdown" and not (isinstance(text, str) and text.strip()):
                problems.append(f"{label}: a field has no label")
            if "id" in item:
                key = str(item["id"])
                if not re.fullmatch(r"[A-Za-z0-9_-]+", key):
                    problems.append(f"{label}: bad id: {key}")
                if key in ids:
                    problems.append(f"{label}: id used twice: {key}")
                ids.add(key)
    return problems


def main(argv):
    problems = check(Path(argv[1] if len(argv) > 1 else "."))
    for problem in problems:
        print(problem)
    if not problems:
        print("OK")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
