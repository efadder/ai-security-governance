# AI Agent Security Gateway

**Can an agent reuse an approval after the message changes?**

![Sample outcomes](preview.svg)

Replay a customer support workflow. The broker checks a trusted principal and resource catalog, matches the full request to a human decision and consumes a valid approval exactly once within the replay. It records a digest instead of copying the message into the report.

## Decision experiment

**What if a reviewer revokes an approval during the replay?** The approved payload and the actor stay the same. Revoking the ticket at the exact delivery tick blocks it. Revoking it later preserves the prior decision. Every replay is held.

| Revocation tick | Delivery at 103 | Replay at 104 | Delivery evidence |
|---|---|---|---|
| Never | CLEAR | HOLD | Consumed an independent approval for this exact request |
| 102 | HOLD | HOLD | Approval revoked |
| 103 | HOLD | HOLD | Approval revoked |
| 104 | CLEAR | HOLD | Consumed an independent approval for this exact request |

Run [experiment.py](experiment.py) to reproduce the table using only the included sample. The [contract tests](test_contract.py) compare its output with this page.

## Try it offline

Download or clone this repository. From the repository root, run the following with Python 3.11+ using only the standard library. The sample is fictional. No credentials or cloud account are needed.

```sh
python run.py --check
python experiment.py
python -m unittest discover -v
python run.py
```

Open `local/index.html` in a browser. Filter by outcome, search the evidence and expand a decision to see its owner and next action.

[Example input](examples/input.json) · [Machine-readable output](examples/result.json) · [Decision logic](engine.py) · [Edge cases](test_engine.py)

## What the sample shows

| Subject | Decision | Evidence |
|---|---|---|
| No approval | REVIEW | Human approval required |
| Modified draft | HOLD | Request changed, approval invalid or outside its time window |
| Permitted action | CLEAR | Consumed an independent approval for this exact request |
| Replay | HOLD | Unknown or already consumed ticket |
| Other tenant | HOLD | Identity, tool or object boundary failed |

**Change one assumption.** Set the expiry to 103. The formerly permitted request now falls on the exclusive expiry boundary and must stop.

## Review boundaries

Optional revoked_at is the first invalid integer tick. Event IDs must be unique and time must be nondecreasing. At equal ticks the input order determines which event can consume the ticket. Tool, reviewer and destination lists require exact identifiers.

The fixture bundles trusted state and untrusted proposals for reproducibility. In a real integration, authenticate the principal outside the model, store approvals separately and atomically consume them in durable storage. Times are integer ticks. No actual tool or LLM is invoked. The label belongs to the resource, so free text still needs independent inspection.

Pass a local JSON file as the first argument to substitute a snapshot. Keep private inputs outside Git. Output files are overwritten in `local/` unless you specify `--out DIR`. The SHA-256 identifies input bytes, without authenticating their origin. Treat exported HTML and JSON as sensitive whenever the source is sensitive. Only consume fresh results from a completed run.

`--require-clear` returns 1 if any decision needs review or a hold. Invalid input, a reference mismatch or an I/O error returns 2. A clear decision applies only to the named check. This repository ships no scheduled jobs.

## Reproduction notes

`python run.py --check` compares the input digest, ordered decisions, owners, evidence, actions and metrics with [the saved report](examples/result.json) and checks [expected statuses](examples/expected.json). It writes no report. A match means the example was reproduced, including any holds. The loader rejects duplicate JSON keys and non-finite numbers.

Use `python run.py --benchmark` to time 51 local evaluations. The timing excludes file access and rendering.

[System card](system-card.md) · [Evaluation protocol](evaluation.md)

[Earlier exercises and documentation](FOUNDATIONS.md) · [All ten projects](https://github.com/efadder/security-architecture-library/blob/main/PORTFOLIO.md)
