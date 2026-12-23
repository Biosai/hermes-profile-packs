#!/usr/bin/env python3
"""Hold every skill added on top of the upstream baseline to the upstream skill shape.

Upstream role skills are a title, a line starting "Use when", then `## Procedure`,
usually `## Decision rules`, and `## Quality gate`, in 150-600 words. Skills added
here keep that shape:

    skill      # Title / Use when ... / ## Procedure / ## Decision rules / ## Quality gate
    workflow   # Title / ## Trigger / ## Steps / ## Decision rules / ## Done when

Two portability sections (docs/PORTABLE_SKILLS.md) come before the procedure, only when
they apply: `## Prerequisites` when the skill declares credentials or commands it needs,
`## Configuration` when it reads settings, opening with the standard sentence from
skill_settings.py (not counted as words of the skill). `## Decision rules` may be left out of a skill.

A hand-written workflow is a SKILL.md under skills/workflows/ without
references/workflow.yaml (those are rendered by sync_workflows.py and skipped here).
Detail that does not fit goes to references/ inside the skill folder.

    python scripts/check_skill_shape.py            # every added skill
    python scripts/check_skill_shape.py PATH ...   # only skills under these paths
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from skill_settings import LOOKUP, own_words, says_where_values_are  # noqa: E402
GENERATED = {"capabilities", "software-development", "research", "productivity", "creative",
             "autonomous-ai-agents", "web", "academy-continuing-education"}
MAX_DESCRIPTION = 60          # Hermes clips longer descriptions in the skill index
MAX_WORDS = {"skill": 650, "workflow": 750}
# Every section of each shape, in order. The optional ones are left out when they say nothing.
SECTIONS = {
    "skill": ["## Prerequisites", "## Configuration", "## Procedure", "## Decision rules", "## Quality gate"],
    "workflow": ["## Trigger", "## Prerequisites", "## Configuration", "## Steps", "## Decision rules", "## Done when"],
}
OPTIONAL = {"skill": {"## Prerequisites", "## Configuration", "## Decision rules"},
            "workflow": {"## Prerequisites", "## Configuration"}}
# Words that mark one team's past incident rather than a rule anyone can use.
RESIDUE = re.compile(r"\b(?:once (?:produced|caused|cost|led|shipped|broke)|last (?:week|month|year)|"
                     r"in (?:19|20)\d\d\b|\(\d{1,2}/\d{1,2}/\d{2,4}\))", re.IGNORECASE)


def added_skills(root: Path) -> list[Path]:
    """SKILL.md files that are not upstream-baselined, not generated and not rendered."""
    baseline = json.loads((root / "capabilities" / "baseline.json").read_text(encoding="utf-8"))["profile_source_files"]
    out = []
    for path in sorted([*root.glob("hermes-*/profiles/*/skills/**/SKILL.md"), *root.glob("shared-skills/*/SKILL.md")]):
        rel = path.relative_to(root).as_posix()
        parts = path.relative_to(root).parts
        if rel in baseline:
            continue
        if parts[0] != "shared-skills":
            first = parts[4]                      # hermes-x/profiles/<p>/skills/<first>/...
            if first in GENERATED:
                continue
            if (path.parent / "references" / "workflow.yaml").is_file():
                continue                          # rendered multi-profile workflow
            copy_of = root / "shared-skills" / path.parent.name / "SKILL.md"
            if first != "workflows" and copy_of.is_file():
                continue                          # byte-identical copy; the source is checked
        out.append(path)
    return out


def kind_of(path: Path, root: Path) -> str:
    return "workflow" if "workflows" in path.relative_to(root).parts[:-2] else "skill"


def check(path: Path, root: Path, registry: set[str]) -> list[str]:
    rel = path.relative_to(root).as_posix()
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not match:
        return [f"{rel}: no YAML frontmatter"]
    errors = []
    try:
        front = yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError as exc:
        return [f"{rel}: frontmatter is not valid YAML ({exc})"]
    body = match.group(2)
    kind = kind_of(path, root)
    if front.get("name") != path.parent.name:
        errors.append(f"{rel}: name must equal the folder name")
    description = str(front.get("description") or "")
    if not description or len(description) > MAX_DESCRIPTION:
        errors.append(f"{rel}: description must be 1-{MAX_DESCRIPTION} characters (has {len(description)})")
    hermes = (front.get("metadata") or {}).get("hermes") or {}
    keys = [c.get("key") for c in hermes.get("config") or []]
    needs = (front.get("required_environment_variables") or front.get("required_credential_files")
             or (hermes.get("prerequisites") or {}).get("commands"))
    for key in keys:
        if key not in registry:
            errors.append(f"{rel}: setting {key!r} is not in docs/PORTABLE_SKILLS.md")
        elif f"`{key}`" not in body:
            errors.append(f"{rel}: declares setting {key!r} but the body never says what it changes")
    headings = re.findall(r"^## .*$", body, re.M)
    for heading in SECTIONS[kind]:
        if heading not in headings and heading not in OPTIONAL[kind]:
            errors.append(f"{rel}: missing section {heading!r}")
    if needs and "## Prerequisites" not in headings:
        errors.append(f"{rel}: declares credentials or commands but has no '## Prerequisites' section")
    if keys and "## Configuration" not in headings:
        errors.append(f"{rel}: reads settings but has no '## Configuration' section")
    elif keys and not says_where_values_are(body.split("\n## Configuration\n", 1)[1]):
        errors.append(f"{rel}: '## Configuration' must open with the sentence that says where current values are: {LOOKUP}")
    for heading in headings:
        if heading not in SECTIONS[kind]:
            errors.append(f"{rel}: section {heading!r} is not part of the {kind} shape (fold it in, or move it to references/)")
    order = [h for h in headings if h in SECTIONS[kind]]
    expected = [h for h in SECTIONS[kind] if h in order]
    if order != expected:
        errors.append(f"{rel}: sections are out of order (expected {', '.join(expected)})")
    if kind == "skill" and not re.search(r"^Use when ", body, re.M):
        errors.append(f"{rel}: no line starting 'Use when' under the title")
    words = own_words(body)
    if words > MAX_WORDS[kind]:
        errors.append(f"{rel}: {words} words (max {MAX_WORDS[kind]}); move detail to references/")
    for link in re.findall(r"\]\((references/[^)#]+)", body):
        if not (path.parent / link).is_file():
            errors.append(f"{rel}: links {link}, which does not exist")
    hit = RESIDUE.search(body)
    if hit:
        errors.append(f"{rel}: reads like one team's incident ({hit.group(0)!r}); keep the rule, drop the story")
    return errors


def main(argv: list[str]) -> int:
    registry = set(re.findall(r"^\| `([a-z_]+\.[a-z_]+)` \|", (ROOT / "docs" / "PORTABLE_SKILLS.md").read_text(encoding="utf-8"), re.M))
    scopes = [Path(a).resolve() for a in argv]
    skills = [p for p in added_skills(ROOT) if not scopes or any(s == p or s in p.parents for s in scopes)]
    errors = [e for path in skills for e in check(path, ROOT, registry)]
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        print(f"{len(errors)} problem(s) in {len(skills)} added skills", file=sys.stderr)
        return 1
    print(f"skill shape OK: {len(skills)} added skills and workflows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
