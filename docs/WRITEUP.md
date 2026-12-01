# Your Logs Are the Leak: fixing PII in CloudWatch Logs with a Well-Architected review

> Fill every [FILL] with real values from YOUR skill report and results/*.json. Delete this line.

## What I built
A small support-ticket API on AWS (API Gateway, Lambda, DynamoDB, defined in SAM) that accepts a customer's name, email, phone and message. All data is synthetic.

## What the review flagged
I ran the Agent Toolkit Well-Architected Review skill (Security pillar), invoked by name. Finding: [FILL: paste the finding title, risk level, best-practice ID(s) and file:line evidence exactly as in docs/skill-report/review-before.md].

## Why I chose it
Logs are copied, retained and read by many people and tools, and they are rarely treated as a data store. This one fix removes sensitive data exposure, shrinks stored data, and needs no change for the API's callers.

## What I changed
1. **Source fix:** stopped logging the full event and the customer email; the handler now logs only a ticket ID and error type (Powertools structured logger).
2. **Safety net:** a CloudWatch Logs data protection policy that audits and masks email addresses and card numbers.
3. **Retention:** 14 days instead of never-expire.

## Before and after
Same 50 requests, same scan script (`scripts/scan_logs.py`).

| Measure | Before | After |
|---|---|---|
| PII strings in logs (email / phone / card) | [FILL before.json pii_total] | [FILL after.json pii_total] |
| Retention | Never expire | 14 days |
| Canary line seen by a reader without `logs:Unmask` | not applicable | masked ([FILL: confirm]) |
| API behaviour (201 x45, 500 x5) | [FILL] | [FILL] |
| Review result on re-run | [FILL] | [FILL] |

## Trade-offs
- Data protection policies add a per-GB scanning cost; I did not quote a dollar figure because pricing varies by region and changes.
- The policy applies only to newly ingested events, and principals with `logs:Unmask` still see original values.
- Fewer log details means less debugging context; ticket IDs let you look up the record where access is controlled.

## Limits
The review inspects code and IaC only. Account-level controls (for example, who holds `logs:Unmask`) are marked "Cannot Determine" and remain a human decision.

## Links
Repo: [FILL]
