#!/usr/bin/env python3
"""Count PII-looking strings in a CloudWatch log group and report retention/size.

Usage:
  python scripts/scan_logs.py <log-group> [--profile P] [--region R]
                              [--since-minutes N] [--label before|after]
Writes results/<label>.json when --label is given.

NOTE: if a data protection policy is active, principals that hold logs:Unmask
(e.g. AdministratorAccess) still see original values. Use a profile that
denies logs:Unmask (see policy/deny-unmask.json) to see what a normal reader sees.
"""
import argparse
import json
import re
import time
import boto3

PATTERNS = {
    "email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "phone": re.compile(r"\+\d{1,3}[-\s]\d{3}[-\s]\d{4}"),
    "card":  re.compile(r"\b(?:\d{4}[ -]?){3}\d{4}\b"),
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("group")
    ap.add_argument("--profile")
    ap.add_argument("--region")
    ap.add_argument("--since-minutes", type=int)
    ap.add_argument("--label")
    a = ap.parse_args()

    session = boto3.Session(profile_name=a.profile, region_name=a.region)
    logs = session.client("logs")

    kwargs = {"logGroupName": a.group}
    if a.since_minutes:
        kwargs["startTime"] = int((time.time() - a.since_minutes * 60) * 1000)

    counts = {k: 0 for k in PATTERNS}
    events = 0
    for page in logs.get_paginator("filter_log_events").paginate(**kwargs):
        for ev in page["events"]:
            events += 1
            for k, rx in PATTERNS.items():
                counts[k] += len(rx.findall(ev["message"]))

    g = logs.describe_log_groups(logGroupNamePrefix=a.group)["logGroups"]
    g = next(x for x in g if x["logGroupName"] == a.group)
    result = {
        "log_group": a.group,
        "events_scanned": events,
        "pii_matches": counts,
        "pii_total": sum(counts.values()),
        "retention_days": g.get("retentionInDays", "Never expire"),
        "stored_bytes": g.get("storedBytes"),
        "scanned_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    print(json.dumps(result, indent=2))
    if a.label:
        with open(f"results/{a.label}.json", "w") as f:
            json.dump(result, f, indent=2)

if __name__ == "__main__":
    main()
