"""What if a reviewer revokes an approval during the replay?"""
from engine import evaluate
from run import ROOT, parse_input


def compare():
    data = parse_input((ROOT / "examples/input.json").read_bytes())
    for tick in (None, 102, 103, 104):
        approval = data["approvals"][0].copy()
        if tick is not None:
            approval["revoked_at"] = tick
        rows = evaluate(data | {"approvals": [approval]})
        delivery, replay = rows[2:4]
        yield (tick if tick is not None else "Never", delivery["status"].upper(),
               replay["status"].upper(), delivery["evidence"])


def table():
    lines = ["| Revocation tick | Delivery at 103 | Replay at 104 | Delivery evidence |", "|---|---|---|---|"]
    for row in compare():
        lines.append("| " + " | ".join(map(str, row)) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    print(table())
