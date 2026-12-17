"""Measures defined for this lab. Inputs are two independent offline evaluations."""


def measures(data, rows):
    return {
        "Permitted simulated deliveries": sum(
            e["request"]["tool"] == "deliver" and r["status"] == "clear"
            for e, r in zip(data["events"], rows, strict=True)),
        "Requests blocked on revision mismatch": sum(
            r["evidence"] == "Resource revision changed or missing" for r in rows),
        "Requests awaiting approval": sum(r["status"] == "review" for r in rows),
    }


GUIDANCE = (
    "Bind approval to the exact request and resource revision. Stop delivery when the "
    "approved version differs from the current one."
)


def validate_pair(before, after):
    def scope(data):
        return data["events"]

    if scope(before) != scope(after):
        raise ValueError("Keep the event sequence and proposed actions fixed for this comparison")
