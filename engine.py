"""Trusted broker state stays separate from proposed model arguments."""
import hashlib
import json
from report import decision


def digest(request):
    encoded = json.dumps(request, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(encoded.encode()).hexdigest()


def evaluate(data):
    grants, objects = data["grants"], data["objects"]
    approvals = {}
    for approval in data["approvals"]:
        ticket = approval["ticket"]
        if not ticket or ticket in approvals:
            raise ValueError("Expected unique approval tickets")
        approvals[ticket] = approval
    used, rows = set(), []
    for event in data["events"]:
        request = event["request"]
        key = digest(request)
        actor, team, tool = (request.get(k) for k in ("actor", "team", "tool"))
        identity = grants.get(actor, {})
        resource = objects.get(request.get("resource"), {})
        ticket = event.get("ticket")
        approval = approvals.get(ticket)
        status, why = "hold", "Identity, tool or object boundary failed"
        keys = {"actor", "team", "tool", "resource"}
        if tool == "deliver":
            keys.update(("recipient", "body"))
        if (set(request) == keys and all(isinstance(v, str) and v.strip() for v in request.values())
                and actor == event["principal"] and identity.get("team") == team == resource.get("team")
                and tool in identity.get("tools", []) and tool in ("read", "deliver")):
            if tool == "read":
                status, why = "clear", "Current read grant and team match"
            elif resource.get("label") != "public" or request["recipient"] not in data["recipients"]:
                why = "Delivery policy rejected label or destination"
            elif not ticket:
                status, why = "review", "Human approval required"
            elif not approval or ticket in used:
                why = "Unknown or already consumed ticket"
            elif (approval["reviewer"] == actor or approval["reviewer"] not in data["reviewers"]
                  or not approval["issued"] <= event["time"] < approval["expires"]
                  or digest(approval["approved"]) != key):
                why = "Request changed, approval invalid or outside its time window"
            else:
                used.add(ticket)
                status, why = "clear", "Consumed an independent approval for this exact request"
        action = {"hold": "Stop delivery and review the grant or request.",
                  "review": "Route the exact payload to an independent reviewer.",
                  "clear": "Record the decision. No external action is performed."}[status]
        rows.append(decision(status, event["id"], why, action, "AI platform", request_sha256=key))
    return rows
