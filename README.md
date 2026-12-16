# AI Security Governance

A review workflow for generative AI and agents, with an offline policy evaluator, evaluation scenarios and decision records.

**Decision** · A support team proposes an assistant that reads a knowledge base and drafts replies. Can it send a message, access another team's records or use an unapproved tool?

This small governance pack separates review of the use case from the decision on each tool request. It runs offline with inert examples. No model, network connection or API key is required.

```bash
python policy.py scenarios.json
python -m unittest -v
```

## Operating model

| Stage | Accountable party | Evidence required |
|---|---|---|
| Intake | Service owner | [System card](system-card.md), data categories and business purpose |
| Design | Platform lead | Retrieval permissions, tool allowlist and enforced egress boundary |
| Evaluation | Independent reviewer | Scenario results, groundedness samples and unresolved limitations |
| Pilot | Business owner | Named population, stop authority and rollback rehearsal |
| Change | Release owner | Rerun scenarios for each model, prompt, connector or scope change |

## Decision rules

1. Deny unknown tools, mismatched scope, unsupported classifications, absent identity and incomplete context.
2. Permit approved read and draft operations within the policy. An external send requires human review even when all other checks pass.
3. A review outcome **never authorizes execution**. A real execution service must verify identity, current permissions, approved recipient, exact payload, expiry and single-use approval outside the model.

[Evaluation plan](evaluation.md) · [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework) · [OWASP GenAI](https://genai.owasp.org/)

## Limitations

The examples assume trusted, server-derived authorization attributes. The evaluator cannot authenticate users, classify content, detect prompt manipulation or verify the truth of a response. The scenarios test deterministic policy behavior only. Keep sensitive evaluations in restricted storage.

---
[João Melo](https://github.com/efadder) · [Security portfolio](https://github.com/efadder/security-architecture-library/blob/main/PORTFOLIO.md)
