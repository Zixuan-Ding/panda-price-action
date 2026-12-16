# SPDX-FileCopyrightText: 2026 Panda Price Action contributors
# SPDX-License-Identifier: AGPL-3.0-only

"""Audit the chronology of a closed-bar replay, without reading market data."""
import argparse
import json
import sys
from pathlib import Path

FIELDS = {"id", "event", "known", "decision", "fill", "status", "basis", "reason"}
STATES = {"pending", "skipped", "invalidated", "missed", "rejected", "filled", "ambiguous"}


def bar(n):
    return type(n) is int and n >= 0


def check(data):
    """Return all detectable errors. Bar numbers use one shared timeline."""
    if not isinstance(data, dict) or set(data) != {"through", "records"}:
        return ["expected through and records"]
    end = data["through"]
    if not bar(end):
        return ["through must be a nonnegative integer"]
    if not isinstance(data["records"], list) or not data["records"]:
        return ["records must be a nonempty list"]
    seen, errors = set(), []
    for i, row in enumerate(data["records"]):
        tag = f"records[{i}]"
        if not isinstance(row, dict) or set(row) != FIELDS:
            errors.append(f"{tag} unexpected or missing fields")
            continue
        if not all(isinstance(row[k], str) and row[k].strip() for k in ("id", "basis", "reason", "status")):
            errors.append(f"{tag} missing text")
            continue
        name = row["id"].strip()
        if name in seen:
            errors.append(f"{tag} duplicate id")
        seen.add(name)
        status = row["status"]
        if status not in STATES:
            errors.append(f"{tag} unknown status")
            continue
        event, known, decision, fill = (row[x] for x in ("event", "known", "decision", "fill"))
        if not bar(event) or any(t is not None and not bar(t) for t in (known, decision, fill)):
            errors.append(f"{tag} invalid bar index")
            continue
        if any(t is not None and t > end for t in (event, known, decision, fill)):
            errors.append(f"{tag} beyond visible data")
        if known is not None and known < event:
            errors.append(f"{tag} evidence predates event")
        if status == "pending":
            if decision is not None or fill is not None:
                errors.append(f"{tag} pending observation cannot decide or fill")
            continue
        if known is None or decision is None or decision < known:
            errors.append(f"{tag} decision needs available evidence")
        if status == "filled":
            if fill is None or decision is None or fill <= decision:
                errors.append(f"{tag} fill must follow the decision bar")
        elif fill is not None:
            errors.append(f"{tag} only a filled record can have a fill")
    return errors


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate field in JSON")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.file.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_fields)
        errors = check(data)
    except (ValueError, OSError, RecursionError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    if errors:
        for msg in errors:
            print(msg, file=sys.stderr)
        return 1
    print(f"OK: {len(data['records'])} records. Chronology only.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
