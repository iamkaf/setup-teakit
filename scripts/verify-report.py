#!/usr/bin/env python3
"""Check that CI ran a real test, captured a frame, and stopped its processes."""

import json
from pathlib import Path
import struct
import sys


def require(condition, message):
    if not condition:
        raise SystemExit(message)


project = Path(sys.argv[1]).resolve()
summary = json.loads((project / "build/teakit/ci-summary.json").read_text())
require(summary["status"] == "passed", "TeaKit did not pass")
require(summary["passed"] == 1 and summary["failed"] == 0, "Expected exactly one successful node")
run = summary["runs"][0]
require(run["result"]["passed"] == 1, "Expected exactly one executed test")
require(run["result"]["failed"] == 0, "A test failed")
require(run["result"].get("skipped", 0) == 0, "The runtime test must not be skipped")

display = run["backgroundDisplay"]
require(display["provider"] == "xvfb", "TeaKit did not use its own virtual display")
display_number = display["display"].removeprefix(":")
require(display_number.isdigit(), "Invalid virtual display number")
require(not Path(f"/tmp/.X11-unix/X{display_number}").exists(), "The virtual display is still running")

instance = json.loads(Path(run["artifactFiles"]["instance"]).read_text())
pid = instance["pid"]
require(isinstance(pid, int) and pid > 0, "Missing Minecraft process ID")
require(not Path(f"/proc/{pid}").exists(), "Minecraft is still running")

attachments = run["result"]["tests"][0]["attachments"]
screenshots = [Path(item["path"]) for item in attachments if item["path"].endswith(".png")]
require(len(screenshots) == 1, "Expected one captured Minecraft frame")
frame = screenshots[0].read_bytes()
require(frame[:8] == b"\x89PNG\r\n\x1a\n", "Screenshot is not a PNG")
width, height = struct.unpack(">II", frame[16:24])
require(width >= 320 and height >= 180, "Screenshot is too small to prove client rendering")
print(f"One real TeaKit test passed; captured {width}x{height}; Minecraft and Xvfb stopped.")
