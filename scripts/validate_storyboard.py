#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys


TOP_LEVEL = {
    "schema_version": int,
    "title": str,
    "kind": str,
    "learning_objective": str,
    "sample": dict,
    "state_legend": list,
    "frames": list,
}
FRAME_LIST_FIELDS = ("changed", "unchanged", "code_refs", "visual_focus")
FRAME_TEXT_FIELDS = ("phase", "title", "action", "before_state", "after_state", "invariant")


def validate(data: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["root: must be a JSON object"]
    for field, expected_type in TOP_LEVEL.items():
        if field not in data:
            errors.append(f"root.{field}: missing")
        elif not isinstance(data[field], expected_type):
            errors.append(f"root.{field}: must be {expected_type.__name__}")
    if errors:
        return errors
    if data["schema_version"] != 1:
        errors.append("root.schema_version: only version 1 is supported")
    if data["kind"] not in {"knowledge-point", "problem"}:
        errors.append("root.kind: must be knowledge-point or problem")
    for field in ("input", "expected_output", "why_this_sample"):
        if not isinstance(data["sample"].get(field), str) or not data["sample"].get(field, "").strip():
            errors.append(f"root.sample.{field}: non-empty string required")
    if not data["state_legend"]:
        errors.append("root.state_legend: at least one legend item required")
    frames = data["frames"]
    if len(frames) < 2:
        errors.append("root.frames: at least two frames required")
    previous_after: str | None = None
    for index, frame in enumerate(frames):
        location = f"root.frames[{index}]"
        if not isinstance(frame, dict):
            errors.append(f"{location}: must be an object")
            continue
        expected_id = f"F{index:02d}"
        if frame.get("id") != expected_id:
            errors.append(f"{location}.id: expected {expected_id}")
        for field in FRAME_TEXT_FIELDS:
            if not isinstance(frame.get(field), str) or not frame.get(field, "").strip():
                errors.append(f"{location}.{field}: non-empty string required")
        for field in FRAME_LIST_FIELDS:
            value = frame.get(field)
            if not isinstance(value, list) or not value or not all(isinstance(item, str) and item.strip() for item in value):
                errors.append(f"{location}.{field}: non-empty string list required")
        before = frame.get("before_state")
        after = frame.get("after_state")
        if isinstance(before, str) and not re.fullmatch(r"S\d{2,}", before):
            errors.append(f"{location}.before_state: use S00-style state ids")
        if isinstance(after, str) and not re.fullmatch(r"S\d{2,}", after):
            errors.append(f"{location}.after_state: use S00-style state ids")
        if previous_after is not None and before != previous_after:
            errors.append(f"{location}.before_state: expected previous after_state {previous_after}")
        if isinstance(after, str):
            previous_after = after
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an algorithm frame-deck storyboard")
    parser.add_argument("storyboard", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.storyboard.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    errors = validate(data)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"OK: {len(data['frames'])} frames form a continuous state chain")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
