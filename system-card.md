# System card · Support drafting pilot

| Field | Example decision |
|---|---|
| Sponsor and stop authority | Support director and on-call lead |
| Scope | Five trained reviewers on an internal sandbox |
| Allowed | Retrieve approved articles and draft a response |
| Excluded | Regulated records, account changes and unsupervised delivery |
| Data path | Scoped retrieval → model → private draft → human review |
| Version record | Record model, template hash, index revision and tool policy before release |
| Storage | No raw prompts in operational logs. Define deletion period and owner before pilot. |
| Exit | Disable tool broker, revoke connector access and return to manual replies |
| Current decision | Pending evaluation. No production authorization. |

Record the reviewer, UTC timestamp, approval expiry, test evidence and open questions before changing the decision.
