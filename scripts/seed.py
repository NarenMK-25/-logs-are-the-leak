#!/usr/bin/env python3
"""Send 50 requests with SYNTHETIC PII. Every 10th request is forced to fail
(id=null is rejected by DynamoDB) so the error path is exercised too.

Usage: python scripts/seed.py <api-url> [--canary <canary-url>]
"""
import json
import sys
import urllib.request
import urllib.error

def post(url, payload):
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode(), method="POST",
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    url = sys.argv[1]
    codes = {}
    for i in range(50):
        payload = {
            "name": f"Test User {i}",
            "email": f"user{i}@example.com",
            "phone": f"+1-555-01{i:02d}",
            "card": "4111 1111 1111 1111",   # public test card number, not real
            "message": "My order is late",
        }
        if i % 10 == 0:
            payload["id"] = None
        code = post(url, payload)
        codes[code] = codes.get(code, 0) + 1
    print("status codes:", codes)   # expected: {500: 5, 201: 45}

    if "--canary" in sys.argv:
        curl = sys.argv[sys.argv.index("--canary") + 1]
        with urllib.request.urlopen(curl, timeout=15) as r:
            print("canary:", r.status)

if __name__ == "__main__":
    main()
