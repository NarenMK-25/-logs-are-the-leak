# Your Logs Are the Leak

A "Let the Agent Review You" hackathon project. The Agent Toolkit **Well-Architected Review skill** is run on a small support-ticket API that writes customer PII into CloudWatch Logs with no expiry. The finding is fixed with three layers, and a script measures the before and after.

> All data in this repo is **synthetic** (fake names, `@example.com` emails, the public test card `4111 1111 1111 1111`).

## Layout

| Path | What it is |
|---|---|
| `v1-before/` | The app as reviewed. Logs the full event, logs the email on errors, log group never expires. |
| `v2-after/` | The fixed app (three layers, below) plus unit tests. |
| `scripts/seed.py` | Sends 50 requests with synthetic PII (every 10th is forced to fail). |
| `scripts/scan_logs.py` | Counts email, phone and card strings in a log group, plus retention and stored bytes. |
| `policy/` | Standalone data protection policy, and an IAM policy that denies `logs:Unmask`. |
| `docs/` | Write-up draft, video script, place for the skill report. |
| `results/` | Measurement output (`before.json`, `after.json`). |

## The three layers (v2-after)

- **A. Source fix.** The handler no longer logs the request. It logs only a ticket ID and an error type, using Powertools structured logging.
- **B. Safety net.** A CloudWatch Logs data protection policy audits and masks email addresses and card numbers, even if someone logs them by mistake later.
- **C. Retention.** The log group keeps 14 days (parameter `LogRetentionDays`) instead of forever.

## Run it (about 1 hour of wall-clock time, mostly waiting)

Prereqs: AWS CLI configured, SAM CLI, Python 3.12, `pip install boto3`.

```bash
# 1. Deploy BEFORE
cd v1-before
sam build && sam deploy --stack-name tickets-before --guided --capabilities CAPABILITY_IAM
# note the ApiUrl and LogGroupName outputs

# 2. Baseline
cd ..
python scripts/seed.py <BEFORE_ApiUrl>
sleep 60
python scripts/scan_logs.py <BEFORE_LogGroupName> --label before

# 3. Run the review skill (record your screen). In your coding agent, in the v1-before/ folder:
#    "Use the aws-well-architected-review skill from the Agent Toolkit to review v1-before/, Security pillar."
#    Ask it to save the report to docs/skill-report/review-before.md

# 4. Deploy AFTER (separate stack, so the log group is fresh)
cd v2-after
pip install -r src/requirements.txt pytest && python -m pytest -q tests
sam build && sam deploy --stack-name tickets-after --guided --capabilities CAPABILITY_IAM

# 5. Replay and measure
cd ..
python scripts/seed.py <AFTER_ApiUrl> --canary <AFTER_CanaryUrl>
sleep 60
python scripts/scan_logs.py <AFTER_LogGroupName> --label after

# 6. Prove the data protection policy with a reader that cannot unmask
#    Create an IAM user/role with policy/deny-unmask.json, configure it as AWS profile "reader", then:
python scripts/scan_logs.py <AFTER_LogGroupName> --profile reader --label after-reader
#    In the console, open the log group as that reader and show the canary line masked.

# 7. Re-run the skill on v2-after/ and save docs/skill-report/review-after.md
```

## Notes and honest limits

- The data protection policy only applies to events ingested **after** it is active, and principals with `logs:Unmask` (for example administrators) still see original values.
- The data protection policy has a per-GB scanning cost. Check current CloudWatch pricing before quoting any dollar figure.
- `before.json` / `after.json` are produced by the scripts. Do not edit them by hand.
- The `/canary` route exists only to demonstrate Layer B. Remove it in a real system.
- Delete both stacks when you are done: `sam delete --stack-name tickets-before` and `sam delete --stack-name tickets-after`.
