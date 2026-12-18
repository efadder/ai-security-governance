# AI Agent Security Gateway

## What exactly did the reviewer approve?

An analyst approves a summary of a model evaluation. The text stays identical. Someone reruns the experiment with a different dataset. Should the earlier approval still apply?

| Change | Delivery | Replay |
|---|---|---|
| none | CLEAR | HOLD |
| model | HOLD | HOLD |
| dataset | HOLD | HOLD |
| evaluation | HOLD | HOLD |
| policy | HOLD | HOLD |
| revocation | HOLD | HOLD |

Run [`python model_review.py`](model_review.py) and [`python -m unittest test_model_review -v`](test_model_review.py). The experiment binds the broker's existing resource revision to a digest of four synthetic artifact IDs. Each row starts a fresh replay. Changing any one component requires a new review. A revoked ticket remains unusable.

Use [a detection evaluation](https://github.com/efadder/microsoft-sentinel-detection-library/blob/main/BEHAVIOR.md) as an example of a report worth binding. This exercise assumes a trusted catalog. It cannot prove the reviewer saw the evidence, validate the model, authenticate a digest or prevent replay across processes. No delivery takes place.

## Agent permissions

**Can an agent reuse an approval after the message changes?**

![Sample outcomes](preview.svg)

Replay a customer support workflow. The broker checks a trusted principal and resource catalog, matches the full request to a human decision and consumes a valid approval exactly once within the replay. It records a digest instead of copying the message into the report.

[Guia em português](GUIA.md) · [Before](examples/input.json) · [Retest](examples/retest.json) · [Measurement code](impact.py)

## Impact and retest

An approval references article-v1 while the current object is article-v2. The payload is unchanged. The previously permitted delivery is blocked and three requests encounter the version check.

| Measure | Before | Retest |
|---|---|---|
| Permitted simulated deliveries | 1 | 0 |
| Requests blocked on revision mismatch | 0 | 3 |
| Requests awaiting approval | 1 | 1 |

**Decision rule.** Bind approval to the exact request and resource revision. Stop delivery when the approved version differs from the current one.

Run the following from the repository root with Python 3.11 or later. The core demo uses the standard library and synthetic inputs. No sign-in or package installation is needed.

```sh
python run.py --check
python retest.py
python -m unittest discover -v
```

Open `local/retest/index.html` to inspect the differences, owners and next actions. The accompanying `comparison.json` contains both input hashes, the measures, the changed records and the complete second evaluation. Hold and review outcomes can be expected in a successful test.

### Repeat with your own scenario

Supply ordered events and independently prepared broker state. Pair `objects[resource].revision` with `approvals[].resource_revision` using exact, nonblank string IDs. When neither is supplied the legacy sample checks only the request digest and other policy conditions. No tool executes.

Copy both samples to a private working directory. Retain the same identifiers and scope, change one assumption and run the command below from this repository. The paths are examples for files in the ignored `local/` directory.

```sh
python retest.py --before local/before.json --after local/after.json --out local/review
```

Replay the same event sequence. Change the broker state separately. Rows match by exact decision subject. A renamed or missing subject requires reconciliation. A changed status alone cannot establish remediation. The command exits 0 after generating a comparison or 2 on an input or execution error. Only consume output from a successful run. Files are replaced individually, so an interrupted run may leave different generations in the folder.

## Decision experiment

**What if a reviewer revokes an approval during the replay?** The approved payload and the actor stay the same. Revoking the ticket at the exact delivery tick blocks it. Revoking it later preserves the prior decision. Every replay is held.

| Revocation tick | Delivery at 103 | Replay at 104 | Delivery evidence |
|---|---|---|---|
| Never | CLEAR | HOLD | Consumed an independent approval for this exact request |
| 102 | HOLD | HOLD | Approval revoked |
| 103 | HOLD | HOLD | Approval revoked |
| 104 | CLEAR | HOLD | Consumed an independent approval for this exact request |

Run [experiment.py](experiment.py) to reproduce the table using only the included sample. The [contract tests](test_contract.py) compare its output with this page.

## Inspect a single run

```sh
python experiment.py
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

The input limit is 16 MiB per JSON file. Pass a local JSON file as the first argument to substitute a snapshot. Keep private inputs outside Git. Output files are overwritten in `local/` unless you specify `--out DIR`. The SHA-256 identifies input bytes, without authenticating their origin. Treat exported HTML and JSON as sensitive whenever the source is sensitive. Only consume fresh results from a completed run.

`--require-clear` returns 1 if any decision needs review or a hold. Invalid input, a reference mismatch or an I/O error returns 2. A clear decision applies only to the named check. This repository ships no scheduled jobs.

## Reproduction notes

`python run.py --check` compares the input digest, ordered decisions, owners, evidence, actions and metrics with [the saved report](examples/result.json) and checks [expected statuses](examples/expected.json). It writes no report. A match means the example was reproduced, including any holds. The loader rejects duplicate JSON keys and non-finite numbers.

Use `python run.py --benchmark` to time 51 local evaluations. The timing excludes file access and rendering.

[System card](system-card.md) · [Evaluation protocol](evaluation.md)

[Earlier exercises and documentation](FOUNDATIONS.md) · [All ten projects](https://github.com/efadder/security-architecture-library/blob/main/PORTFOLIO.md)
