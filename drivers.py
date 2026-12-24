#!/usr/bin/env python3
"""
THE DRIVERS — Ricky's Windows road, the proper driver set.

The Captain's ruling: the bench is a Microsoft build, so it
carries the PROPER DRIVERS — the graphics/audio/input driver
layer a Windows machine needs for the games and the panel —
sourced ONLY from official maker/Microsoft channels, never
random driver sites. drivers-manifest.json is the set.

This module is the fetch/verify logic the house installer uses
on the target Windows machine:
  - validate the manifest (structure, official channels only);
  - verify a fetched file against a recorded SHA-256 before it
    is ever installed;
  - check a channel's reachability (a reading, not an install).

On THIS bench machine (Linux) the logic is proven as far as it
honestly can be — manifest validation, channel reachability,
and checksum verification against a local file. The installs
themselves run on the Windows machine, by the installer, with
the maker's own verification. No fake driver installs are
claimed anywhere: this module installs nothing.

Whatever the official drivers themselves contain is the
drivers' business (the Captain's close on the question). The
graphics translation layer rides in the set unnamed, as ruled;
component names and licenses live in the house's internal
record, COMPONENTS.txt.

Readable source, per the house code rule. Standard library only.

Run:  python3 drivers.py --validate
      python3 drivers.py --check-channels
      python3 drivers.py --verify <file> <sha256>
"""

import hashlib
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST_PATH = os.path.join(HERE, "drivers-manifest.json")

OFFICIAL_CHANNEL_MARKERS = (
    "microsoft.com", "aka.ms", "libsdl.org", "github.com/libsdl-org",
    "lunarg.com", "github.com/doitsujin", "nvidia.com", "amd.com",
    "intel.com",
)


def load_manifest():
    with open(MANIFEST_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def validate_manifest(manifest=None):
    """Structure + channel discipline. Returns (ok, problems)."""
    manifest = manifest or load_manifest()
    problems = []
    if manifest.get("manifest") != "ricky-drivers/1":
        problems.append("manifest header is not ricky-drivers/1")
    entries = manifest.get("entries") or []
    if not entries:
        problems.append("no driver entries")
    for entry in entries:
        for field in ("name", "layer", "channel", "url", "fetch", "verify"):
            if field not in entry:
                problems.append("%s: missing field %s"
                                % (entry.get("name", "?"), field))
        url = entry.get("url", "")
        if not url.startswith("https://"):
            problems.append("%s: channel URL is not https" % entry.get("name"))
        elif not any(marker in url for marker in OFFICIAL_CHANNEL_MARKERS):
            problems.append("%s: channel is not a recognized official "
                            "maker/Microsoft channel" % entry.get("name"))
        for extra in entry.get("also", []):
            if not any(marker in extra for marker in OFFICIAL_CHANNEL_MARKERS):
                problems.append("%s: extra channel not official: %s"
                                % (entry.get("name"), extra))
    return not problems, problems


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def verify_file(path, expected_sha256):
    """The installer's gate: a fetched driver file installs only
    if its hash matches the recorded hash. Proven here on any
    local file."""
    actual = sha256_of(path)
    return actual.lower() == expected_sha256.lower(), actual


def check_channels(timeout=8):
    """Reachability of each official channel — a reading, not an
    install. Returns [(entry name, status)] where status is an
    HTTP code or the error's name."""
    manifest = load_manifest()
    out = []
    for entry in manifest["entries"]:
        url = entry["url"]
        try:
            req = urllib.request.Request(url, method="HEAD",
                                         headers={"User-Agent": "Ricky-Bench"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                out.append((entry["name"], "HTTP %d" % resp.status))
        except Exception as err:
            out.append((entry["name"], "not reached: %s" % type(err).__name__))
    return out


def main(argv):
    if "--validate" in argv:
        ok, problems = validate_manifest()
        print("Manifest: %s" % ("VALID" if ok else "PROBLEMS"))
        for problem in problems:
            print("  - " + problem)
        entries = load_manifest()["entries"]
        print("Entries: %d" % len(entries))
        for entry in entries:
            print("  %-46s %s" % (entry["name"], entry["channel"]))
        return 0 if ok else 1
    if "--check-channels" in argv:
        for name, status in check_channels():
            print("  %-46s %s" % (name, status))
        return 0
    if "--verify" in argv:
        idx = argv.index("--verify")
        ok, actual = verify_file(argv[idx + 1], argv[idx + 2])
        print("File: %s\nSHA-256: %s\nVerdict: %s"
              % (argv[idx + 1], actual, "MATCH" if ok else "NO MATCH"))
        return 0 if ok else 1
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
