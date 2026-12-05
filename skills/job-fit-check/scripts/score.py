#!/usr/bin/env python3
"""Deterministic job-fit score. Reads JSON on stdin, prints JSON. Arithmetic only."""
import json
import math
import sys

TYPE_W = {"must": 3, "nice": 1}
CATEGORIES = ("skills", "tools", "experience", "domain", "qualifications")
MUST_CAP = 60
BANDS = [(80, "Strong fit - apply"), (65, "Good fit - apply after fixes"),
         (50, "Stretch - apply only with clear positioning"), (0, "Skip or upskill first")]


def _validate(data):
    if not isinstance(data, dict):
        raise ValueError("input must be a JSON object")
    reqs = data.get("requirements")
    if not isinstance(reqs, list) or not reqs:
        raise ValueError("'requirements' must be a non-empty list")
    weights = data.get("category_weights", {})
    if not isinstance(weights, dict):
        raise ValueError("'category_weights' must be an object")
    for name, w in weights.items():
        if name not in CATEGORIES:
            raise ValueError(f"unknown category in weights: {name!r}")
        if type(w) not in (int, float) or not math.isfinite(w) or not 0.5 <= w <= 1.0:
            raise ValueError(f"weight for {name!r} must be between 0.5 and 1.0")
    seen = set()
    for i, r in enumerate(reqs):
        if not isinstance(r, dict):
            raise ValueError(f"requirement {i} must be an object")
        for key in ("id", "text", "type", "category", "grade"):
            if key not in r:
                raise ValueError(f"requirement {i} is missing {key!r}")
        rid = str(r["id"])
        if rid in seen:
            raise ValueError(f"duplicate requirement id: {rid}")
        seen.add(rid)
        if r["type"] not in ("must", "nice"):
            raise ValueError(f"{rid}: type must be 'must' or 'nice'")
        if r["category"] not in CATEGORIES:
            raise ValueError(f"{rid}: category must be one of {', '.join(CATEGORIES)}")
        if type(r["grade"]) is not int or not 0 <= r["grade"] <= 3:
            raise ValueError(f"{rid}: grade must be an integer 0-3")
        if r["grade"] > 0 and not str(r.get("evidence") or "").strip():
            raise ValueError(f"{rid}: grade above 0 needs quoted resume evidence")
    return reqs, weights


def score(data):
    reqs, weights = _validate(data)
    num = den = 0.0
    subs, missing = {}, []
    for r in reqs:
        w = TYPE_W[r["type"]] * weights.get(r["category"], 1.0)
        got = w * r["grade"] / 3
        num += got
        den += w
        s = subs.setdefault(r["category"], [0.0, 0.0])
        s[0] += got
        s[1] += w
        if r["type"] == "must" and r["grade"] == 0:
            missing.append(r["text"])
    # Round half up (Python's round() would send 64.5 to 64).
    raw = math.floor(100 * num / den + 0.5 + 1e-9)
    total = min(raw, MUST_CAP) if missing else raw
    verdict = next(v for t, v in BANDS if total >= t)
    if missing and total >= 50:
        verdict += " (must-have missing)"
    return {"score": total, "uncapped_score": raw, "verdict": verdict,
            "missing_must_haves": missing,
            "sub_scores": {k: math.floor(100 * a / b + 0.5 + 1e-9)
                           for k, (a, b) in subs.items()}}


if __name__ == "__main__":
    try:
        print(json.dumps(score(json.load(sys.stdin)), indent=2))
    except ValueError as exc:  # includes JSONDecodeError
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)
