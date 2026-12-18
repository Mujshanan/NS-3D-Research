#!/usr/bin/env python3
"""Generate Lean conformance examples from the shared reuse identity JSON."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "conformance" / "reuse_identity_vectors.json"
OUTPUT = ROOT / ".lake" / "ReuseIdentityConformance.lean"


def lean_string(value: str) -> str:
    # Fixture identifiers and commitments are UTF-8 strings; JSON quoting
    # produces Lean-compatible quoted literals for the current schema.
    return json.dumps(value, ensure_ascii=True)


def identity_list(items: list[dict[str, str]]) -> str:
    values = [
        "{ componentId := "
        + lean_string(item["component_id"])
        + ", commitment := "
        + lean_string(item["commitment"])
        + " }"
        for item in items
    ]
    return "[" + ", ".join(values) + "]"


def main() -> None:
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    if data.get("schema_version") != "gatts-reuse-conformance-v1":
        raise SystemExit("unsupported reuse identity fixture schema")

    lines = [
        "/- Generated from conformance/reuse_identity_vectors.json; do not edit. -/",
        "import GATTS.IdentitySafeReuse",
        "open GATTS.CMI.IdentitySafeReuse",
        "",
    ]
    for index, vector in enumerate(data["vectors"]):
        recorded = identity_list(vector["recorded"])
        current = identity_list(vector["current"])
        changed = vector["expected_first_changed_index"]
        expected_changed = "none" if changed is None else f"some {changed}"
        expected_release = "true" if vector["expected_release"] else "false"
        lines.extend([
            f"/-- Shared reuse identity vector: {vector['id']} -/",
            f"def recorded_{index} : List ReuseIdentity := {recorded}",
            f"def current_{index} : List ReuseIdentity := {current}",
            f"example : firstChanged recorded_{index} current_{index} = {expected_changed} := by rfl",
            f"example : crtMayRelease recorded_{index} current_{index} = {expected_release} := by rfl",
            "",
        ])

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
