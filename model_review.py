"""Bind a simulated delivery to a specific model, evaluation and input revision."""
import re

from engine import digest, evaluate
from run import ROOT, parse_input


def revision(manifest):
    keys = {"model", "dataset", "evaluation", "policy"}
    if (not isinstance(manifest, dict) or set(manifest) != keys or
            any(not isinstance(v, str) or not re.fullmatch("[0-9a-f]{64}", v)
                for v in manifest.values())):
        raise ValueError("Expected four SHA-256 digests from the trusted catalog")
    return digest(manifest)


def compare(approved, current, revoked_at=None):
    data = parse_input((ROOT / "examples/input.json").read_bytes())
    ticket = data["approvals"][0]
    ticket["resource_revision"] = revision(approved)
    data["objects"][ticket["approved"]["resource"]]["revision"] = revision(current)
    if revoked_at is not None:
        ticket["revoked_at"] = revoked_at
    return [row for row in evaluate(data) if row["subject"] in ("Permitted action", "Replay")]


def table():
    manifest = {k: digest([k, 1]) for k in ("model", "dataset", "evaluation", "policy")}
    lines = ["| Change | Delivery | Replay |", "|---|---|---|"]
    for change in ("none", *manifest, "revocation"):
        current = manifest | {change: digest([change, 2])} if change in manifest else manifest
        first, replay = compare(manifest, current, 103 if change == "revocation" else None)
        lines.append(f'| {change} | {first["status"].upper()} | {replay["status"].upper()} |')
    return "\n".join(lines)


if __name__ == "__main__":
    print(table())
