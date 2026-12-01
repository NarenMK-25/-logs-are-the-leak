# 3-minute video script (stay under 3:00)

| Time | Show | Say |
|---|---|---|
| 0:00-0:20 | Architecture sketch or console | "Logs are a data store nobody treats like one. This ticket API sends customer details into CloudWatch, and keeps them forever." |
| 0:20-0:50 | Run seed.py, open the log group, then scan_logs.py output (before.json) | "Same 50 requests. Raw emails, phones and card numbers sit in the logs. The scan counts [N] PII strings. Retention: never expire." |
| 0:50-1:30 | Screen recording of the skill running by name, then the finding | "I ran the Agent Toolkit Well-Architected Review skill, invoked by name. It fetched the live framework and flagged [finding] at [file:line]." |
| 1:30-2:20 | Show the diff: app.py, then the log group's policy and retention in the template | "Three layers. Stop logging it. A data protection policy as a safety net. Cap retention." |
| 2:20-2:50 | Replay, scan_logs.py after.json, canary masked for the reader without Unmask, API still returns 201/500 | "Same requests. [N] to 0. Even a deliberate mistake is masked. The API behaves the same." |
| 2:50-3:00 | Re-run result | "The review agrees. Account-level controls stay a human call." |

Tips: record the skill run separately and speed it up (it can take about 7 minutes). Blur nothing: all data is synthetic.
