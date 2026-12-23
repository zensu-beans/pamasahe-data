#!/usr/bin/env python3
"""Validate data/fare_rules.json. Standard library only, so CI needs no installs.

Usage: python3 -I tools/validate_data.py [path]
Exit code 0 = valid, 1 = problems found.
"""
import json
import sys
from datetime import date
from pathlib import Path

MODES = {"jeepney", "uvExpress", "bus", "tricycle"}
STATUSES = {"placeholder", "verified"}


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def is_date(v):
    try:
        date.fromisoformat(v)
        return True
    except (TypeError, ValueError):
        return False


def check_rule(rule, seen_ids):
    errs = []
    rid = rule.get("id")
    if not isinstance(rid, str) or not rid:
        return ["missing id"]
    if rid in seen_ids:
        errs.append("duplicate id")
    seen_ids.add(rid)

    if rule.get("mode") not in MODES:
        errs.append(f"mode must be one of {sorted(MODES)}")
    if not isinstance(rule.get("regulated"), bool):
        errs.append("regulated must be true or false")
    if not is_date(rule.get("effective_date")):
        errs.append("effective_date must be YYYY-MM-DD")
    if rule.get("status") not in STATUSES:
        errs.append(f"status must be one of {sorted(STATUSES)}")

    if rule.get("regulated") is True:
        for key in ("base_meters", "base_centavos", "per_km_centavos"):
            if not is_int(rule.get(key)) or rule[key] < 0:
                errs.append(f"{key} must be a whole number >= 0")
    elif rule.get("regulated") is False:
        low, high = rule.get("typical_low_centavos"), rule.get("typical_high_centavos")
        if not (is_int(low) and is_int(high)) or low <= 0 or high < low:
            errs.append("unregulated rules need typical_low_centavos <= typical_high_centavos")

    if rule.get("status") == "verified":
        if not rule.get("source_url"):
            errs.append("verified rules need a source_url")
        if not is_date(rule.get("verified_on")):
            errs.append("verified rules need verified_on (YYYY-MM-DD)")
        elif date.fromisoformat(rule["verified_on"]) > date.today():
            errs.append("verified_on is in the future")
    else:
        if rule.get("source_url") or rule.get("verified_on"):
            errs.append("a placeholder must not claim a source or a verified date")
    return errs


def main(argv):
    path = Path(argv[1]) if len(argv) > 1 else Path("data/fare_rules.json")
    try:
        rules = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read {path}: {exc}")
        return 1
    if not isinstance(rules, list):
        print("ERROR: top level must be a list of rules")
        return 1

    seen, failed = set(), False
    for i, rule in enumerate(rules):
        for err in check_rule(rule, seen):
            failed = True
            print(f"ERROR rule #{i} ({rule.get('id', '?')}): {err}")

    placeholders = sum(1 for r in rules if r.get("status") == "placeholder")
    print(f"{len(rules)} rules checked, {placeholders} still placeholders")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
