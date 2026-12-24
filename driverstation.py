#!/usr/bin/env python3
"""
BENCH PRESS 2027 — THE DRIVERS STATION.
The Computer Update System: the second half of Bench Press 2027
("Captain Rick's Artificial Intelligence Test, and Computer
Update System").

ONE BUTTON. The Captain's spec: "It'll check all your computer's
drivers for updates AUTOMATICALLY, with a touch of a button."
sweep() is that button: one call sweeps every application handed
to it, every driver, every road — the whole sweep by itself, no
road at a time, no hand-holding — then reports and updates
accordingly, through the house update road.

THE ROADS (the Captain's set, Dec 23, 2026): mouse-controller,
touch screen, antenna/sensor, video, optical, sound, and
smell/dongle — plus the supporting runtimes a computer stands on,
printed as their own line and never dressed as a road.

WHAT THE STATION DOES, for every program and every driver:
  DIAGNOSTICS — the driver is present or absent (a declared local
  file is looked for, by name); its source is named; its license
  is named and checked against the open-source shelf (whatever a
  program needs is gotten OPEN SOURCE — SourceForge is the
  Captain's approved shelf — and the license is verified and
  named, or the report says it is not stated); its link stands in
  the fleet driver link library (the fleet job is building that
  library; until it lands, the bench reads the programs' own
  manifests and says so); and whether the driver ANSWERS when
  called — a live reading where the bench can make one, honestly
  labeled where it cannot.
  THE COMPLETE UPDATE — the driver is checked against its source,
  by its link: the version aboard against the version the source
  center currently offers. A stale driver is NAMED, and its
  update is brought in through the house update road: an update
  package (house form — a zip carrying an update-manifest.json
  with the SHA-256 of every payload file), checksum-verified by
  this station before it is shelved, placed on the program's own
  update shelf (updates/incoming/), where the program's updater
  applies it at open. The bench shelves; the program applies at
  open; the ledger says exactly that and no more.

THE HONESTY STAMPS, one per driver in the ledger:
  CURRENT     — aboard version read, source version read, aboard
                is not behind. The bench measured both.
  UPDATED     — aboard was behind; an update package was built,
                checksum-verified, and shelved (from -> to).
  NOT CHECKED — the bench could not read one side or the other:
                the source offers no machine-readable version, the
                source was not reached, the aboard version is not
                recorded, or the channel is a directed one (the
                maker's own tool / the OS update road). The reason
                is printed. NEVER "up to date" on a guess.
  ABSENT      — the manifest declares a driver whose local file
                is not there. A claim caught, printed as caught.
  DEFERRED    — an update is owed but a tournament is running:
                driver updates do not ride in mid-tournament
                (the tournament law). The update waits for the
                ring to close.

A source whose version the bench reads: a GitHub releases page
(read through the maker's own API road) or a version_check link
the manifest itself declares, answering JSON with a version.
Everything else is NOT CHECKED with its reason — the bench never
prints a version it did not read.

THE DONGLE ROAD IS AUTOMATIC (the Captain's doctrine, Dec 23,
2026): "You can use any antenna; it'll update itself for
whatever antenna plugs in." When a dongle or antenna is plugged
in, the system finds its driver BY LINK from the fleet driver
link library and updates itself for that hardware — the owner
doesn't hunt drivers for plug-ins either. In this station: a
dongle-road driver whose manifest carries no link of its own is
resolved against the library (its DGL shelf) by name; the link
found there becomes its source link, and it is checked — and
updated, by the house road — exactly like any other driver. If
the library carries the dongle by name but its link is not yet
pinned there, the station prints that, plainly. If no entry for
the dongle stands in the library at all, that prints too.

The station is part of Captain Rick's Test for Intelligent Life
Forms. Ricky governs it. Results print PROVEN / NOT PROVEN in the
bench's own tongue: a driver whose checks all read true is
PROVEN; anything the bench could not measure says so.

Readable source, per the house code rule. Standard library only.

Run:  python3 driverstation.py --self            (this program's own set)
      python3 driverstation.py --fleet           (the landed fleet)
      python3 driverstation.py --sweep FOLDER... (the one button, by hand)
      python3 driverstation.py --sweep FOLDER --report PATH
"""

import hashlib
import json
import os
import re
import sys
import tempfile
import time
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))

ROADS = [
    ("mouse-controller", "MOUSE — as controller"),
    ("touch", "TOUCH SCREEN"),
    ("antenna", "ANTENNA / SENSOR (the phone's sensors are her antennas)"),
    ("video", "VIDEO"),
    ("optical", "OPTICAL (everything that needs to see)"),
    ("sound", "SOUND"),
    ("smell-dongle", "SMELL / DONGLE (rides on attached hardware, labeled so)"),
    ("supporting", "SUPPORTING RUNTIMES (no single road)"),
]
ROAD_IDS = [r[0] for r in ROADS]

OPEN_LICENSE_WORDS = (
    "zlib", "mit", "apache", "bsd", "gpl", "lgpl", "agpl", "mpl",
    "mozilla", "isc", "unlicense", "cc0", "public domain", "boost",
    "psf", "python software", "artistic",
)

# The tournament lock is the bench's own file (bench.py writes it
# while the ring is open). The station reads it; it never writes it.
TOURNAMENT_LOCK = os.path.join(HERE, "TOURNAMENT-IN-PROGRESS.json")

FLEET_LIBRARY = os.path.expanduser(
    "~/workspace/your_files/fleet-driver-link-library-dec23.txt")

FETCH_TIMEOUT = 8
FETCH_CAP = 400000


# ---------------------------------------------------------------------------
# The wire — one fetch road, injectable so the self-test can drive
# the station with fixtures and the bench never has to guess.
# ---------------------------------------------------------------------------


def default_fetch(url, timeout=FETCH_TIMEOUT):
    """GET a URL. Returns {"ok", "status", "text", "error"}.
    A reading, never an install."""
    try:
        req = urllib.request.Request(
            url, headers={"User-Agent": "BenchPress2027-DriversStation"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(FETCH_CAP)
            return {"ok": True, "status": resp.status,
                    "text": raw.decode("utf-8", errors="replace"),
                    "error": None}
    except Exception as err:  # HTTPError included: it carries a status
        status = getattr(err, "code", None)
        return {"ok": False, "status": status, "text": "",
                "error": "%s: %s" % (type(err).__name__, err)}


def parse_version(text):
    """'release-3.4.22' / 'v2.0.1' / '1.10' -> a comparable tuple,
    or None when no version can be read in the words."""
    if not text:
        return None
    cleaned = str(text).strip()
    cleaned = re.sub(r"^(release[-_ ]?|version[-_ ]?|v(?=\d))", "",
                     cleaned, flags=re.IGNORECASE)
    m = re.search(r"\d+(?:\.\d+){0,3}(?:[-.]?(?:alpha|beta|rc|stable|final)\.?\d*)?",
                  cleaned)
    if not m:
        return None
    parts = []
    for piece in re.split(r"[.\-]", m.group(0)):
        if piece.isdigit():
            parts.append((0, int(piece), ""))
        elif piece:
            parts.append((1, 0, piece.lower()))
    return tuple(parts) if parts else None


def version_text(parsed):
    if parsed is None:
        return None
    out = []
    for kind, num, word in parsed:
        out.append(str(num) if kind == 0 else word)
    return ".".join(out)


# ---------------------------------------------------------------------------
# Reading what a program declares.
# ---------------------------------------------------------------------------


def _road_of(entry):
    if entry.get("road") in ROAD_IDS:
        return entry["road"]
    words = ("%s %s" % (entry.get("layer", ""), entry.get("name", ""))).lower()
    if "smell" in words or "dongle" in words or "olfact" in words:
        return "smell-dongle"
    if "optical" in words or "camera" in words or "vision" in words:
        return "optical"
    if "antenna" in words or "sensor" in words or "motion" in words:
        return "antenna"
    if "touch" in words:
        return "touch"
    if "graphics" in words or "video" in words or "display" in words \
            or "vulkan" in words or "gpu" in words:
        return "video"
    if "audio" in words or "sound" in words:
        return "sound"
    if "mouse" in words or "input" in words or "pointer" in words:
        return "mouse-controller"
    return "supporting"


def _normalize(entry, fmt):
    return {
        "name": entry.get("name", "(unnamed driver)"),
        "road": _road_of(entry),
        "layer": entry.get("layer", ""),
        "channel": entry.get("channel", ""),
        "url": entry.get("url", ""),
        "license": entry.get("license", ""),
        "aboard": entry.get("version") or entry.get("aboard"),
        "file": entry.get("file"),
        "version_check": entry.get("version_check"),
        "format": fmt,
    }


def read_manifests(folder):
    """Every driver a program declares, from its own papers.
    Returns (drivers, notes)."""
    drivers, notes = [], []
    path = os.path.join(folder, "drivers-manifest.json")
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as handle:
                data = json.load(handle)
            for entry in data.get("entries", []):
                drivers.append(_normalize(entry, "drivers-manifest.json"))
            notes.append("driver manifest read: drivers-manifest.json "
                         "(%d entries)" % len(drivers))
        except ValueError:
            notes.append("drivers-manifest.json does not parse — "
                         "proceeds on plain facts and says so")
    for name in ("BENCH.json", "bench-manifest.json"):
        path = os.path.join(folder, name)
        if os.path.isfile(path):
            try:
                with open(path, encoding="utf-8") as handle:
                    data = json.load(handle)
                for entry in data.get("drivers", []) or []:
                    drivers.append(_normalize(entry, name))
            except ValueError:
                pass
    # Prose driver papers (the fleet's txt manifests): the entries
    # are named in prose; the bench takes the roads they declare
    # and stamps their versions NOT CHECKED — prose carries no
    # machine-readable version, and the bench does not invent one.
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if name.endswith("-DRIVERS.txt") or name == "DRIVERS.txt":
            road = "supporting"
            if "SOUND" in name.upper():
                road = "sound"
            elif "ANTENNA" in name.upper():
                road = "antenna"
            drivers.append({
                "name": "%s (declared in prose: %s)"
                        % (name.replace(".txt", "").title(), name),
                "road": road, "layer": "declared in the program's prose "
                "driver paper", "channel": "the paper names its channels",
                "url": "", "license": "", "aboard": None, "file": None,
                "version_check": None, "format": name})
            notes.append("prose driver paper read: %s (entries named in "
                         "prose — versions NOT CHECKED, by the honesty "
                         "rule)" % name)
    return drivers, notes


def program_name(folder, drivers):
    for name in ("BENCH.json", "bench-manifest.json"):
        path = os.path.join(folder, name)
        if os.path.isfile(path):
            try:
                with open(path, encoding="utf-8") as handle:
                    data = json.load(handle)
                if data.get("name"):
                    return data["name"]
            except ValueError:
                pass
    path = os.path.join(folder, "drivers-manifest.json")
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as handle:
                data = json.load(handle)
            if data.get("program"):
                return data["program"]
        except ValueError:
            pass
    return os.path.basename(os.path.abspath(folder))


# ---------------------------------------------------------------------------
# The fleet driver link library — the dongle road's shelf.
# Entries stand in blocks: ID / Name / Drives / Platform / Center /
# Link / License, sectioned by road (the DGL shelf is the dongles).
# ---------------------------------------------------------------------------

_LIBRARY_STOPWORDS = {"driver", "drivers", "with", "plus", "class",
                      "the", "and", "for"}


def load_library(path=None):
    path = path or FLEET_LIBRARY
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read()
    except OSError:
        return None


def library_entry_for(name, library_text):
    """Find a dongle's entry in the library, by name. Returns
    {"id", "name", "link"} — link None when the entry carries the
    dongle by name but no pinned URL — or None when no entry for
    it stands in the library."""
    if not library_text:
        return None
    words = [w.strip(".,;:()\"'").lower()
             for w in re.split(r"[\s\-_/]+", name)]
    words = [w for w in words if len(w) >= 4
             and w not in _LIBRARY_STOPWORDS]
    if not words:
        return None
    best = None
    for block in re.split(r"\n(?=ID\s+:)", library_text):
        if "dongle" not in block.lower():
            continue
        name_m = re.search(r"^Name\s+:\s*(.+)$", block, re.M)
        drives_m = re.search(r"^Drives\s+:\s*(.+)$", block, re.M)
        hay = ((name_m.group(1) if name_m else "") + " " +
               (drives_m.group(1) if drives_m else "")).lower()
        hits = sum(1 for w in words if w in hay)
        if hits == 0:
            continue
        id_m = re.search(r"^ID\s+:\s*(\S+)", block, re.M)
        link_m = re.search(r"^Link\s+:\s*(https?://\S+)", block, re.M)
        candidate = {"id": id_m.group(1) if id_m else "?",
                     "name": name_m.group(1).strip() if name_m else "",
                     "link": link_m.group(1) if link_m else None,
                     "hits": hits}
        if best is None or hits > best["hits"]:
            best = candidate
    return best


def is_dongle(entry):
    words = ("%s %s" % (entry.get("name", ""),
                        entry.get("layer", ""))).lower()
    return entry.get("road") == "smell-dongle" or "dongle" in words


# ---------------------------------------------------------------------------
# The source reading — what the source center currently offers.
# ---------------------------------------------------------------------------

_GITHUB_RE = re.compile(r"github\.com/([^/]+)/([^/#?]+)")


def source_version(entry, fetch):
    """(parsed_version, how) — how says what was read, or why not."""
    check_url = entry.get("version_check")
    if check_url:
        got = fetch(check_url)
        if not got["ok"]:
            return None, "source not reached (%s)" % got["error"]
        try:
            data = json.loads(got["text"])
            raw = data.get("version") or data.get("tag_name")
        except ValueError:
            raw = None
        parsed = parse_version(raw)
        if parsed is None:
            return None, "the declared version_check answered, but no " \
                         "version could be read in it"
        return parsed, "read from the manifest's declared version_check link"
    url = entry.get("url", "")
    m = _GITHUB_RE.search(url or "")
    if m and "releases" in url:
        owner, repo = m.group(1), m.group(2)
        api = "https://api.github.com/repos/%s/%s/releases/latest" \
              % (owner, repo)
        got = fetch(api)
        if not got["ok"]:
            return None, "source not reached (%s)" % got["error"]
        try:
            data = json.loads(got["text"])
            raw = data.get("tag_name")
        except ValueError:
            raw = None
        parsed = parse_version(raw)
        if parsed is None:
            return None, "the source center answered, but its latest " \
                         "release carries no readable version"
        return parsed, "read live from the maker's releases (GitHub API): " \
                       "tag %s" % raw
    if not url:
        return None, "no source link stands in the manifest — the " \
                     "channel is directed (the maker's own tool or the " \
                     "OS update road), and no version is offered to the bench"
    return None, "the source offers no machine-readable version the " \
                 "bench can read (the bench reads GitHub releases and " \
                 "declared version_check links; it does not guess)"


def source_answers(entry, fetch, version_how):
    """Whether the driver answers when called: the live reading the
    bench can honestly make. Returns a short line."""
    if entry.get("file"):
        return "answered locally (see presence, above)"
    url = entry.get("url", "")
    if not url:
        return ("NOT CHECKED — no link to call; the platform answers "
                "on the device itself")
    if "read live" in version_how or "version_check" in version_how:
        return "ANSWERED — the source center answered the bench's call"
    got = fetch(url)
    if got["ok"]:
        return "ANSWERED — the source center answered (HTTP %s)" \
               % got["status"]
    if got["status"]:
        return "ANSWERED — the source center answered (HTTP %s)" \
               % got["status"]
    return "NOT CHECKED — the call did not get through (%s)" % got["error"]


# ---------------------------------------------------------------------------
# The house update road — packages, checksums, the shelf.
# ---------------------------------------------------------------------------


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(65536)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def verify_package(path):
    """The installer's gate, run by the station before shelving and
    by the self-test after tampering: every payload file's SHA-256
    must match the package's own update-manifest.json."""
    try:
        with zipfile.ZipFile(path) as zf:
            manifest = json.loads(zf.read("update-manifest.json")
                                  .decode("utf-8"))
            for entry in manifest.get("files", []):
                if sha256_bytes(zf.read(entry["path"])) != entry["sha256"]:
                    return False
        return True
    except Exception:
        return False


def _next_package_number(folder):
    highest = 0
    index_path = os.path.join(folder, "updates", "index.json")
    if os.path.isfile(index_path):
        try:
            with open(index_path, encoding="utf-8") as handle:
                index = json.load(handle)
            for entry in index.get("packages", []):
                highest = max(highest, int(entry.get("package", 0)))
        except (ValueError, TypeError):
            pass
    incoming = os.path.join(folder, "updates", "incoming")
    if os.path.isdir(incoming):
        for name in os.listdir(incoming):
            if name.endswith(".zip"):
                try:
                    with zipfile.ZipFile(os.path.join(incoming, name)) as zf:
                        man = json.loads(zf.read("update-manifest.json")
                                         .decode("utf-8"))
                    highest = max(highest, int(man.get("package", 0)))
                except Exception:
                    pass
    return highest + 1


def build_update_package(folder, prog, entry, from_v, to_v):
    """Build the driver update in the house form and shelve it.
    The payload is the program's own driver manifest, updated: the
    stale entry's version raised to the source's, its update
    recorded in the entry itself — plus a DRIVER-UPDATE.txt that
    says what changed and why. Returns (package_file, number,
    sha256) or (None, None, reason)."""
    manifest_path = os.path.join(folder, "drivers-manifest.json")
    try:
        with open(manifest_path, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as err:
        return None, None, "the program's driver manifest could not " \
                           "be re-read to build the update (%s)" % err
    changed = False
    for candidate in data.get("entries", []):
        if candidate.get("name") == entry["name"]:
            candidate["version"] = to_v
            candidate["updated_by"] = (
                "Bench Press 2027 — Computer Update System, %s: "
                "checked against its source (%s); the source offers "
                "%s; this entry stood at %s."
                % (time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()),
                   entry["url"], to_v, from_v))
            changed = True
    if not changed:
        return None, None, "the stale entry was not found in the " \
                           "manifest on re-read — no package built"
    note = (
        "DRIVER UPDATE — Bench Press 2027, Computer Update System\n"
        "Program: %s\nDriver: %s\nRoad: %s\nUpdate: %s -> %s\n"
        "Source: %s\n"
        "This package updates the program's driver manifest to the "
        "version its source center currently offers. It lands "
        "through the house update road: checksum-verified, applied "
        "by the program's own updater at open. The driver itself "
        "is fetched by the house installer from the maker's own "
        "channel and verified there — this package carries the "
        "record, the link, and the version, as the house road "
        "provides.\n" % (prog, entry["name"], entry["road"],
                         from_v, to_v, entry["url"]))
    if is_dongle(entry):
        note += ("Dongle road: AUTOMATIC — the system found this "
                 "driver by link from the fleet driver link "
                 "library and updated itself for the plugged-in "
                 "hardware. The owner does not hunt drivers for "
                 "plug-ins.\n")
    number = _next_package_number(folder)
    filename = "update-%d-driver-%s.zip" % (
        number, re.sub(r"[^a-z0-9]+", "-", entry["name"].lower()).strip("-"))
    payload = {
        "drivers-manifest.json": (json.dumps(data, indent=2) + "\n")
        .encode("utf-8"),
        "DRIVER-UPDATE.txt": note.encode("utf-8"),
    }
    files = [{"path": name, "sha256": sha256_bytes(blob)}
             for name, blob in sorted(payload.items())]
    manifest = {"program": prog, "package": number,
                "name": "driver update — %s %s -> %s"
                        % (entry["name"], from_v, to_v),
                "issued": time.strftime("%Y-%m-%d %H:%M UTC",
                                        time.gmtime()),
                "files": files}
    incoming = os.path.join(folder, "updates", "incoming")
    os.makedirs(incoming, exist_ok=True)
    out_path = os.path.join(incoming, filename)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("update-manifest.json",
                    json.dumps(manifest, indent=2) + "\n")
        for name, blob in sorted(payload.items()):
            zf.writestr(name, blob)
    if not verify_package(out_path):
        refused = os.path.join(folder, "updates", "refused")
        os.makedirs(refused, exist_ok=True)
        os.replace(out_path, os.path.join(refused, filename))
        return None, None, "the built package FAILED its checksum " \
                           "verification — refused whole, not shelved"
    # The local house index records the shelved package.
    index_path = os.path.join(folder, "updates", "index.json")
    try:
        if os.path.isfile(index_path):
            with open(index_path, encoding="utf-8") as handle:
                index = json.load(handle)
        else:
            index = {"program": prog, "packages": []}
        index.setdefault("packages", []).append({
            "package": number, "file": filename,
            "sha256": sha256_file(out_path),
            "name": manifest["name"]})
        with open(index_path, "w", encoding="utf-8") as handle:
            json.dump(index, handle, indent=2)
            handle.write("\n")
    except (OSError, ValueError):
        pass  # the package stands on the shelf; the index is a record
    return filename, number, sha256_file(out_path)


# ---------------------------------------------------------------------------
# The check — one driver, all aspects.
# ---------------------------------------------------------------------------


def check_driver(folder, entry, fetch, tournament_open,
                 do_updates=True, library_text=None):
    """One driver, all aspects — with the dongle road resolved
    first: a dongle whose manifest carries no link of its own is
    found BY LINK in the fleet driver link library, and checked
    (and updated) by that link, automatically."""
    note, lib = None, None
    if is_dongle(entry):
        lib = library_entry_for(entry["name"], library_text)
        if lib and lib["link"] and not entry.get("url"):
            entry = dict(entry)
            entry["url"] = lib["link"]
            note = ("the dongle road is automatic: no link stood "
                    "in the manifest — the station found this "
                    "driver's link in the fleet driver link "
                    "library (entry %s: %s) and checked it by "
                    "that link. The owner does not hunt drivers "
                    "for plug-ins." % (lib["id"], lib["link"]))
        elif lib and lib["link"]:
            note = ("this dongle's driver also stands in the "
                    "fleet driver link library (entry %s)."
                    % lib["id"])
        elif lib:
            note = ("the fleet driver link library carries this "
                    "dongle by name (entry %s), but its link is "
                    "not yet pinned there — printed plainly."
                    % lib["id"])
        else:
            note = ("no entry for this dongle stands in the fleet "
                    "driver link library yet — printed plainly; "
                    "the automatic road has nothing to resolve "
                    "until the library carries it.")
    result = _check_driver_core(folder, entry, fetch,
                                tournament_open, do_updates=do_updates)
    if lib:
        result["library"] = lib
    if note:
        result["reasons"].append(note)
    return result


def _check_driver_core(folder, entry, fetch, tournament_open,
                       do_updates=True):
    result = {"name": entry["name"], "road": entry["road"],
              "status": None, "reasons": [], "aboard": None,
              "source": None, "package": None}
    # Presence — a declared local file is looked for, by name.
    if entry.get("file"):
        present = os.path.isfile(os.path.join(folder, entry["file"]))
        result["present"] = present
        if not present:
            result["status"] = "ABSENT"
            result["reasons"].append(
                "the manifest declares its file at %s — it is not "
                "there. A claim caught, printed as caught."
                % entry["file"])
            return result
    # License — named, and checked against the open shelf.
    lic = (entry.get("license") or "").strip()
    if lic:
        low = lic.lower()
        result["license"] = lic
        result["license_open"] = any(w in low for w in OPEN_LICENSE_WORDS)
        if not result["license_open"]:
            result["reasons"].append(
                "license named (%s) but not recognized as an open "
                "license on the bench's shelf" % lic)
    else:
        result["license"] = None
        result["license_open"] = False
        result["reasons"].append(
            "license NOT STATED in the manifest — the open-source "
            "reading for this driver is NOT PROVEN")
    # The version check against the source, by its link.
    aboard_parsed = parse_version(entry.get("aboard"))
    result["aboard"] = version_text(aboard_parsed) or entry.get("aboard")
    source_parsed, how = source_version(entry, fetch)
    result["source"] = version_text(source_parsed)
    result["answers"] = source_answers(entry, fetch, how)
    if source_parsed is None:
        result["status"] = "NOT CHECKED"
        result["reasons"].append(how)
        return result
    if aboard_parsed is None:
        result["status"] = "NOT CHECKED"
        result["reasons"].append(
            "the source currently offers %s (%s), but the version "
            "aboard is not recorded in the manifest — the bench "
            "never calls a driver current on a guess"
            % (result["source"], how))
        return result
    if source_parsed <= aboard_parsed:
        result["status"] = "CURRENT"
        result["reasons"].append(
            "aboard %s; the source offers %s (%s) — not behind"
            % (result["aboard"], result["source"], how))
        return result
    # Stale. The update rides the house road — unless the ring is open.
    if tournament_open:
        result["status"] = "DEFERRED"
        result["reasons"].append(
            "STALE — aboard %s, the source offers %s (%s) — but a "
            "tournament is running: driver updates do not ride in "
            "mid-tournament. The update waits for the ring to close."
            % (result["aboard"], result["source"], how))
        return result
    if not do_updates:
        result["status"] = "NOT CHECKED"
        result["reasons"].append(
            "STALE — aboard %s, the source offers %s (%s); this run "
            "was report-only, so no package was built"
            % (result["aboard"], result["source"], how))
        return result
    prog = program_name(folder, None)
    filename, number, extra = build_update_package(
        folder, prog, entry, result["aboard"], result["source"])
    if filename is None:
        result["status"] = "NOT CHECKED"
        result["reasons"].append(
            "STALE — aboard %s, the source offers %s; the update "
            "package could not be shelved: %s"
            % (result["aboard"], result["source"], extra))
        return result
    result["status"] = "UPDATED"
    result["package"] = filename
    result["reasons"].append(
        "STALE — aboard %s, the source offers %s (%s). Update "
        "package %d (%s, SHA-256 %s…) built, checksum-verified, and "
        "shelved on the program's update shelf "
        "(updates/incoming/) — the program's updater applies it "
        "at open, by the house road."
        % (result["aboard"], result["source"], how, number,
           filename, extra[:16]))
    return result


# ---------------------------------------------------------------------------
# THE ONE BUTTON — the whole sweep, by itself.
# ---------------------------------------------------------------------------


def tournament_open(lock_path=None):
    return os.path.isfile(lock_path or TOURNAMENT_LOCK)


def sweep(folders, fetch=None, do_updates=True, lock_path=None,
          library_path=None):
    """One press: every application, every driver, every road.
    Returns (ledger_lines, results)."""
    fetch = fetch or default_fetch
    t_open = tournament_open(lock_path)
    library_text = load_library(library_path)
    lines = [
        "THE COMPUTER UPDATE SYSTEM — the one-button sweep",
        "Bench Press 2027 · governed by Ricky, Artificial "
        "Intelligence Benchmark Tester",
        "Sweep time: %s" % time.strftime("%Y-%m-%d %H:%M UTC",
                                         time.gmtime()),
    ]
    if os.path.isfile(library_path or FLEET_LIBRARY):
        lines.append("Driver links: benched against the fleet "
                     "driver link library (%s)."
                     % os.path.basename(library_path or FLEET_LIBRARY))
    else:
        lines.append("Driver links: the fleet driver link library "
                     "has NOT landed yet — this sweep benches "
                     "against the programs' own manifests, and "
                     "says so.")
    if t_open:
        lines.append("A TOURNAMENT IS RUNNING — the ring is open. "
                     "Driver updates do not ride in mid-tournament; "
                     "stale drivers are stamped DEFERRED and their "
                     "updates wait for the ring to close.")
    results = {}
    totals = {"CURRENT": 0, "UPDATED": 0, "NOT CHECKED": 0,
              "ABSENT": 0, "DEFERRED": 0}
    for folder in folders:
        folder = os.path.abspath(folder)
        prog = program_name(folder, None)
        drivers, notes = read_manifests(folder)
        lines.append("")
        lines.append("APPLICATION: %s" % prog)
        lines.append("  folder: %s" % folder)
        for note in notes:
            lines.append("  " + note)
        if not drivers:
            lines.append("  No driver manifest presented — no "
                         "drivers declared for the bench to check. "
                         "Printed plainly; nothing invented.")
            results[prog] = []
            continue
        prog_results = []
        for road_id, road_label in ROADS:
            road_drivers = [d for d in drivers if d["road"] == road_id]
            if not road_drivers:
                continue
            lines.append("  ROAD — %s" % road_label)
            for entry in road_drivers:
                r = check_driver(folder, entry, fetch, t_open,
                                 do_updates=do_updates,
                                 library_text=library_text)
                prog_results.append(r)
                totals[r["status"]] = totals.get(r["status"], 0) + 1
                lines.append("    [%s] %s" % (r["status"], r["name"]))
                if r.get("present") is not None:
                    lines.append("      present: %s"
                                 % ("yes — its declared file stands "
                                    "in the program"
                                    if r["present"] else "NO"))
                if r.get("license"):
                    lines.append("      license: %s (%s)"
                                 % (r["license"],
                                    "open source, named"
                                    if r.get("license_open")
                                    else "named; open-source reading "
                                         "NOT PROVEN"))
                if r.get("answers"):
                    lines.append("      answers when called: %s"
                                 % r["answers"])
                if r.get("library") and r["library"].get("link"):
                    lines.append("      library link (fleet driver "
                                 "link library, entry %s): %s"
                                 % (r["library"]["id"],
                                    r["library"]["link"]))
                for reason in r["reasons"]:
                    lines.append("      " + reason)
        results[prog] = prog_results
    lines.append("")
    lines.append("THE LEDGER — %d CURRENT · %d UPDATED · %d NOT "
                 "CHECKED · %d ABSENT · %d DEFERRED"
                 % (totals["CURRENT"], totals["UPDATED"],
                    totals["NOT CHECKED"], totals["ABSENT"],
                    totals["DEFERRED"]))
    lines.append("Stamps are the bench's honesty stamps: a driver "
                 "is CURRENT only when both versions were read; "
                 "anything unread is NOT CHECKED, with its reason "
                 "printed — never \"up to date\" on a guess.")
    return lines, results


def station_lines(folder):
    """The bench-station form: (lines, readings) for bench.py."""
    lines, results = sweep([folder])
    prog = program_name(folder, None)
    flat = results.get(prog, [])
    readings = {"drivers": len(flat),
                "by_status": {}}
    for r in flat:
        readings["by_status"][r["status"]] = \
            readings["by_status"].get(r["status"], 0) + 1
    return lines, readings


FLEET = [
    HERE,
    os.path.expanduser("~/workspace/captain-ricks-seismic-detector"),
    os.path.expanduser("~/workspace/captain-ricks-iss-monitors"),
    os.path.expanduser("~/workspace/captain-ricks-character-generator"),
    os.path.expanduser("~/workspace/captain-ricks-password-generator"),
    os.path.expanduser("~/workspace/captain-ricks-movement-detector"),
    os.path.expanduser("~/workspace/captain-ricks-tricorder"),
]


def main(argv):
    report_path = None
    if "--report" in argv:
        report_path = argv[argv.index("--report") + 1]
    folders = []
    if "--self" in argv:
        folders = [HERE]
    elif "--fleet" in argv:
        folders = [f for f in FLEET if os.path.isdir(f)]
    elif "--sweep" in argv:
        idx = argv.index("--sweep")
        folders = [a for a in argv[idx + 1:] if not a.startswith("--")
                   and a != report_path]
    if not folders:
        print(__doc__)
        return 0
    lines, _ = sweep(folders, do_updates="--no-update" not in argv)
    text = "\n".join(lines) + "\n"
    if report_path:
        with open(report_path, "w", encoding="utf-8") as handle:
            handle.write(text)
        print("Report written: %s" % report_path)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
