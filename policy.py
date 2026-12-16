"""Demonstrate a pre-execution decision. No tools are actually called."""
import argparse
import json


def decide(context):
    if not isinstance(context, dict) or context.get("authenticated") is not True:
        return "DENY"
    if context.get("authorized") is not True:
        return "DENY"
    team = context.get("team")
    if not isinstance(team, str) or not team.strip() or team != context.get("resource_team"):
        return "DENY"
    if context.get("classification") not in ("public", "internal"):
        return "DENY"
    tool = context.get("tool")
    if tool in ("read_article", "draft"):
        return "ALLOW"
    if tool == "send" and context["classification"] == "public":
        return "REVIEW"
    return "DENY"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("scenarios", type=argparse.FileType())
    cases = json.load(p.parse_args().scenarios)
    failed = 0
    for case in cases:
        result = decide(case["input"])
        print(case["name"], result)
        failed += result != case["expected"]
    raise SystemExit(int(bool(failed) or not cases))
