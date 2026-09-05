#!/usr/bin/env python3
"""Remove runtime authentication tokens before uploading TeaKit reports."""

import json
from pathlib import Path
import sys


def redact(value):
    if isinstance(value, dict):
        return {key: redact(item) for key, item in value.items() if key != "token"}
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


for report in Path(sys.argv[1]).rglob("*.json"):
    report.write_text(json.dumps(redact(json.loads(report.read_text())), indent=2) + "\n")
