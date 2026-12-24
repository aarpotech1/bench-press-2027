#!/usr/bin/env python3
"""
BENCH PRESS 2027 — THE INTAKE: ADD A PROGRAM.

Station 1 of the bench scans what a design carries. THIS station
is the other door the Captain ordered on Dec 23, 2026: the door
by which a program is ADDED to the bench to be benchmarked —
inserted, registered, and given a seat of its own.

    "You gotta be able to put two AIs together in one room and
     let them debate. You gotta be able to insert each individual
     artificial intelligence program individually — I gotta be
     able to insert Grok, or insert Minty Moe."

HOW A PROGRAM IS ADDED — the Captain's road, in plain words:

  1. The Captain names ONE program and hands the bench its
     folder (or its install package, unzipped to a folder).
     One insertion at a time: one program, one registry entry,
     one seat of its own. Nothing is bulk-loaded.
  2. The Intake reads the inserted program's own papers —
     its BENCH.json manifest first, if it carries one — and
     writes down honestly what they state: its name, its
     stated version, how many files it carries, how many
     bytes. What its papers do not state, the registry
     prints UNSTATED. The bench never invents a fact about
     a guest.
  3. The Intake sorts the program by KIND, from what it
     finds, and records the road by which the bench will
     test it (below). A package whose kind cannot be told
     is HELD AT THE DOOR — registered as held, given no
     seat, and never seated wrong.
  4. A seated program's files are copied into its own seat
     folder inside the bench's registry. From that moment
     the program runs INSIDE the bench's walls, under the
     Containment Law (below). Adding is not testing: the
     bench runs a seated program only when the Captain
     calls it to its seat.

THE THREE KINDS, AND THE ROAD FOR EACH:

  AI RIG — an artificial intelligence program, seated through
    its own interface. The bench puts to it: its attributes
    and values checked against its own papers, questions,
    and the games library. This road carries BOTH of the
    Captain's calls: a SOLO BENCHMARK of one AI on its own,
    as needed, and the DEBATE CHAMBER (debate.py), where two
    AI rigs sit face to face. The Captain's own AIs are
    inserted one by one on this road — Minty Moe, Terry,
    Stan, Sonny, Bob — each on his word, each in its own
    seat.
  PANEL — a panel program (it carries an HTML panel). The
    bench drives it seat by seat: every button, every knob,
    the sound, counted passes under the bench's laws.
  PYTHON — a Python program. The bench runs it headless
    against its own declared self-test, plus the bench's
    own probes, each in a subprocess, each with a timeout,
    each named in the report — the bench's standing honest
    limit, unchanged.

NAMED SEATS — OUTSIDE AIs: an outside AI may have no package
to insert. For such a one the Captain may order a NAMED SEAT:
the registry holds the AI's name, the road by which the bench
would reach it (its own public interface, as the record
supports), and its state. A named seat is NOT a connection.
Reaching an outside AI happens only on the Captain's word for
that AI, and no substitute may ever be seated under another
AI's name.

THE EXPERIENCE ROADS (the Captain, Dec 23, 2026): "We can test
joysticks, we can test optical, we can test sound, we can test
analog buttons — we can test everything that the AI needs to
experience on this benchmark test." An inserted program is
tested across the full surface it experiences the world
through — joysticks, optical (sight), sound (hearing and
voice), analog buttons, and the rest of the senses and
controls a subject can be given. Each road is tested and
recorded the bench's honest way: REAL where the machine truly
senses, SIMULATED — labeled simulated — where it is simulated.
The Intake records which experience roads an inserted program
can take, from its own papers (its manifest's "experience"
list); unstated stays unstated.

KINDERGARTEN'S FOUNDATION (the Captain, Dec 23, 2026): "It'll
start with a thousand word dictionary — each AI gets a
minimum thousand word dictionary." Every AI inserted at this
station starts with a dictionary of at least 1,000 words —
its starting vocabulary, drawn from the bench's one
dictionary stock (the first 1,000 words of scowl-words.txt,
counted, not guessed) and written into its seat as
starting-dictionary.txt. The registry entry records the
student's starting dictionary: the count, the source, and
where it stands.

THE CONTAINMENT LAW (the Captain, Dec 23, 2026): "This is a
real benchmark for AI, so make it contained." Every inserted
program runs INSIDE the bench's walls: its own seat folder,
no reaching out of the bench, no writing outside its seat,
no calling home, no touching another seat's program. The
bench holds the only door. In code: every path the bench
resolves for a seated program passes through resolve_in_seat
below, which refuses any road that leaves the seat folder —
and every refusal is written to the intake log, in the open.

THE PURPOSE LAW (the Captain, Dec 23, 2026): "This is all for
AI and human learning only — it's not to harm either one.
It's for human and AI only. Nothing this company writes will
harm either. We're here to help the future." And his reason:
"That way the person writing code and the AI can learn and
improve." The record this station keeps serves both sides of
the desk — the person who wrote the program, and the program
itself. Both are the students.

THE INTEGRITY LAW (the Captain, Dec 23, 2026): "This is a
tool, this is a benchmark — you can't compromise it. This
sets the standards." The registry is never altered after the
fact: an entry is written once, at insertion, from the
program's own papers, and stands. Counts are never dressed.

THE RULED-OUT PROGRAM STAYS OUT — one fleet program is ruled
out of this bench entirely by the Captain's standing ruling,
written in README.txt: she is not registered here, not seated,
and never this station's example. The ruling binds this build.

Readable source, per the house code rule. Standard library
only. Run the station's own reading of the registry with:

  python3 intake.py            (prints the registry)
  python3 intake.py --log      (prints the intake log)
"""

import hashlib
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bench as bench_mod

REGISTRY_DIRNAME = "registry"
REGISTRY_FILENAME = "registry.json"
LOG_FILENAME = "intake-log.txt"
SEATS_DIRNAME = "seats"

KIND_AI_RIG = "ai-rig"
KIND_PANEL = "panel"
KIND_PYTHON = "python"
KINDS = (KIND_AI_RIG, KIND_PANEL, KIND_PYTHON)

KIND_ROADS = {
    KIND_AI_RIG: ("seated through its own interface — attributes "
                  "and values checked, questions put, knowledge "
                  "tests taken; solo benchmark on the Captain's "
                  "call, or the Debate Chamber when he calls "
                  "for two"),
    KIND_PANEL: ("driven seat by seat — every button, every "
                 "knob, the sound, counted passes"),
    KIND_PYTHON: ("run headless against its own declared "
                  "self-test plus the bench's probes, each in a "
                  "subprocess with a timeout, named in the "
                  "report"),
}

# THE EXPERIENCE ROADS — the full surface a subject experiences
# the world through, as the Captain named them. An inserted
# program's own papers say which of these roads it can take;
# the registry records them, and unstated stays unstated.
EXPERIENCE_ROADS = [
    "joysticks",
    "optical (sight)",
    "sound (hearing and voice)",
    "analog buttons",
    "digital buttons and keys",
    "touch",
    "motion and position",
    "text and language",
]

STATE_SEATED = "SEATED — registered, inside the walls, awaiting the Captain's call"
STATE_HELD = "HELD AT THE DOOR — kind cannot be told; not seated"
STATE_NAMED = "NAMED SEAT — no connection attempted; reached only on the Captain's word for this AI"

# KINDERGARTEN'S FOUNDATION — the Captain's floor: each AI
# starts with a minimum thousand word dictionary.
STARTING_DICTIONARY_WORDS = 1000
STARTING_DICTIONARY_FILE = "starting-dictionary.txt"
DICTIONARY_STOCK = os.path.join(HERE, "scowl-words.txt")


def starting_dictionary(count=STARTING_DICTIONARY_WORDS):
    """The first `count` words of the bench's one dictionary —
    a student's starting vocabulary, drawn from the bench's
    stock and counted honestly."""
    words = []
    with open(DICTIONARY_STOCK, encoding="utf-8") as handle:
        for line in handle:
            word = line.strip()
            if word:
                words.append(word)
            if len(words) >= count:
                break
    return words


class ContainmentRefusal(Exception):
    """A road tried to leave a seat's walls. The bench refuses,
    and the refusal is logged — never silent."""


def _now():
    return time.strftime("%Y-%m-%d %H:%M:%S %Z", time.localtime())


def detect_kind(folder, manifest, entries):
    """Sort an inserted program by kind, from what it carries.
    The manifest's own declaration stands first; then the shape
    of the package speaks. Returns None when the kind cannot be
    told — the program is then held at the door."""
    declared = str(manifest.get("kind", "")).strip().lower()
    if declared in KINDS:
        return declared
    paths = [entry["path"].lower() for entry in entries]
    if any(path.endswith((".html", ".htm")) for path in paths):
        return KIND_PANEL
    if manifest.get("player") or manifest.get("seat"):
        return KIND_AI_RIG
    if manifest.get("selftest") or \
            any(path.endswith(".py") for path in paths):
        return KIND_PYTHON
    return None


class Intake:
    """The bench's registry of added programs. One Intake keeps
    one registry folder: registry.json (the entries), seats/
    (one folder per seated program), intake-log.txt (the open
    record of insertions, seatings, and refusals)."""

    def __init__(self, root=None):
        self.root = root or os.path.join(HERE, REGISTRY_DIRNAME)
        self.registry_path = os.path.join(self.root, REGISTRY_FILENAME)
        self.log_path = os.path.join(self.root, LOG_FILENAME)
        self.seats_dir = os.path.join(self.root, SEATS_DIRNAME)

    # -- the open record -------------------------------------------

    def log(self, line):
        os.makedirs(self.root, exist_ok=True)
        with open(self.log_path, "a", encoding="utf-8") as handle:
            handle.write("%s  %s\n" % (_now(), line))

    def read_log(self):
        if not os.path.isfile(self.log_path):
            return ""
        with open(self.log_path, encoding="utf-8") as handle:
            return handle.read()

    # -- the registry ----------------------------------------------

    def entries(self):
        if not os.path.isfile(self.registry_path):
            return []
        with open(self.registry_path, encoding="utf-8") as handle:
            data = json.load(handle)
        return data.get("entries", [])

    def _save(self, entries):
        os.makedirs(self.root, exist_ok=True)
        with open(self.registry_path, "w", encoding="utf-8") as handle:
            json.dump({"station": "THE INTAKE — ADD A PROGRAM",
                       "program": "BENCH PRESS 2027",
                       "entries": entries}, handle, indent=2)
            handle.write("\n")

    def find(self, name):
        for entry in self.entries():
            if entry["name"] == name:
                return entry
        return None

    def _next_seat(self, entries):
        used = {entry["seat"] for entry in entries if entry["seat"]}
        number = 1
        while "SEAT %02d" % number in used:
            number += 1
        return "SEAT %02d" % number

    # -- insertion: one program, one entry, one seat ----------------

    def insert(self, source_folder):
        """Add ONE program from its folder. Reads its own papers,
        sorts its kind, and — when the kind can be told — copies
        it into its own seat folder inside the walls. Returns the
        registry entry written."""
        source_folder = os.path.abspath(source_folder)
        if not os.path.isdir(source_folder):
            raise ContainmentRefusal(
                "insertion refused: %s is not a folder the bench "
                "can read" % source_folder)
        manifest = bench_mod.load_manifest(source_folder)
        entries_walk = bench_mod.walk_design(source_folder)
        name = manifest.get("name") or os.path.basename(source_folder)
        kind = detect_kind(source_folder, manifest, entries_walk)
        experience = manifest.get("experience")
        if not isinstance(experience, list):
            experience = None
        entries = self.entries()
        record = {
            "name": name,
            "kind": kind if kind else "UNSTATED — cannot be told",
            "source": "inserted",
            "version": manifest.get("version"),
            "what": manifest.get("what"),
            "experience_roads": experience,
            "files": len(entries_walk),
            "bytes": sum(entry["bytes"] for entry in entries_walk),
            "manifest_presented": manifest.get("_presented"),
            "road": KIND_ROADS.get(kind),
            "starting_dictionary": None,
            "seat": None,
            "seat_folder": None,
            "state": STATE_HELD,
            "inserted": _now(),
        }
        if kind is None:
            entries.append(record)
            self._save(entries)
            self.log("HELD AT THE DOOR — %s: the kind cannot be "
                     "told from its papers (%d files, %d bytes); "
                     "no seat given" % (name, record["files"],
                                         record["bytes"]))
            return record
        seat = self._next_seat(entries)
        seat_folder = os.path.join(self.seats_dir, seat.replace(" ", "-"))
        os.makedirs(seat_folder, exist_ok=True)
        for entry in entries_walk:
            target = self.resolve_in_seat_path(seat_folder,
                                               entry["path"])
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copyfile(os.path.join(source_folder,
                                         entry["path"]), target)
        record["seat"] = seat
        record["seat_folder"] = os.path.relpath(seat_folder, HERE) \
            if os.path.commonpath([seat_folder, HERE]) == HERE \
            else seat_folder
        record["state"] = STATE_SEATED
        if kind == KIND_AI_RIG:
            words = starting_dictionary()
            with open(os.path.join(seat_folder,
                                   STARTING_DICTIONARY_FILE),
                      "w", encoding="utf-8") as handle:
                handle.write("\n".join(words) + "\n")
            record["starting_dictionary"] = {
                "words": len(words),
                "source": "the bench's one dictionary stock "
                          "(scowl-words.txt), first %d words"
                          % len(words),
                "file": STARTING_DICTIONARY_FILE,
            }
            self.log("STARTING DICTIONARY — %s: %d words issued "
                     "from the bench's stock into %s"
                     % (name, len(words), seat))
        entries.append(record)
        self._save(entries)
        self.log("INSERTED — %s (%s) at %s: %d files, %d bytes, "
                 "version %s" % (name, kind, seat, record["files"],
                                 record["bytes"],
                                 record["version"] or "UNSTATED"))
        return record

    def insert_named_seat(self, name, road):
        """Register a NAMED SEAT for an outside AI that has no
        package to insert. The registry holds the name, the road
        by which the bench would reach it, and its state. A seat
        is not a connection: nothing is reached, nothing is
        called, and no substitute may ever sit under this name."""
        entries = self.entries()
        seat = self._next_seat(entries)
        seat_folder = os.path.join(self.seats_dir, seat.replace(" ", "-"))
        os.makedirs(seat_folder, exist_ok=True)
        with open(os.path.join(seat_folder, "SEAT.txt"), "w",
                  encoding="utf-8") as handle:
            handle.write(
                "NAMED SEAT — %s\n"
                "Held for: %s\n"
                "The road by which the bench would reach it: %s\n"
                "State: %s\n"
                "No package was inserted and no connection has "
                "been attempted. This seat is reached only on "
                "the Captain's word for this AI, and no substitute "
                "may ever be seated under this name.\n"
                % (seat, name, road, STATE_NAMED))
        record = {
            "name": name,
            "kind": KIND_AI_RIG,
            "source": "named-seat",
            "version": None,
            "what": None,
            "experience_roads": None,
            "files": 0,
            "bytes": 0,
            "manifest_presented": None,
            "road": road,
            "seat": seat,
            "seat_folder": os.path.relpath(seat_folder, HERE)
            if os.path.commonpath([seat_folder, HERE]) == HERE
            else seat_folder,
            "starting_dictionary": {
                "words": STARTING_DICTIONARY_WORDS,
                "source": "the bench's one dictionary stock — "
                          "stands ready, issued when the seat "
                          "is taken up",
                "file": None,
            },
            "state": STATE_NAMED,
            "inserted": _now(),
        }
        entries.append(record)
        self._save(entries)
        self.log("NAMED SEAT — %s at %s by the road: %s (no "
                 "connection attempted)" % (name, seat, road))
        return record

    # -- containment: the bench holds the only door -----------------

    def resolve_in_seat_path(self, seat_folder, relpath):
        """Resolve a path INSIDE one seat folder, or refuse.
        Every road the bench walks for a seated program passes
        through here: a path that climbs out of the seat — by
        '..', by an absolute road, by any trick — is refused,
        and the refusal is written to the intake log."""
        seat_abs = os.path.abspath(seat_folder)
        target = os.path.abspath(os.path.join(seat_abs, relpath))
        if target != seat_abs and \
                os.path.commonpath([target, seat_abs]) != seat_abs:
            self.log("CONTAINMENT REFUSAL — a road tried to leave "
                     "%s for %s; refused at the bench's door"
                     % (seat_abs, relpath))
            raise ContainmentRefusal(
                "containment: %r leaves the seat folder %s — "
                "refused" % (relpath, seat_abs))
        return target

    def seat_folder_for(self, entry):
        folder = entry.get("seat_folder")
        if not folder:
            return None
        if not os.path.isabs(folder):
            folder = os.path.join(HERE, folder)
        return folder

    def write_in_seat(self, entry, relpath, text):
        """Write a file for a seated program — inside its seat
        or not at all."""
        folder = self.seat_folder_for(entry)
        if folder is None:
            raise ContainmentRefusal(
                "containment: %s holds no seat; nothing may be "
                "written for it" % entry.get("name"))
        target = self.resolve_in_seat_path(folder, relpath)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8") as handle:
            handle.write(text)
        return target

    def read_in_seat(self, entry, relpath):
        folder = self.seat_folder_for(entry)
        if folder is None:
            raise ContainmentRefusal(
                "containment: %s holds no seat; nothing may be "
                "read for it" % entry.get("name"))
        target = self.resolve_in_seat_path(folder, relpath)
        with open(target, encoding="utf-8") as handle:
            return handle.read()


def registry_lines(intake=None):
    """The registry, printed plain for the Captain."""
    intake = intake or Intake()
    entries = intake.entries()
    lines = ["THE INTAKE — ADD A PROGRAM: the registry",
             "%d entries" % len(entries)]
    for entry in entries:
        roads = entry.get("experience_roads")
        lines.append(
            "  %s — %s [%s] version %s · %d files · %d bytes · %s"
            % (entry["seat"] or "(no seat)", entry["name"],
               entry["kind"], entry["version"] or "UNSTATED",
               entry["files"], entry["bytes"], entry["state"]))
        lines.append(
            "      experience roads: %s"
            % (", ".join(roads) if roads else "UNSTATED"))
    return lines


if __name__ == "__main__":
    _intake = Intake()
    if "--log" in sys.argv:
        print(_intake.read_log() or "(the intake log stands empty)")
    else:
        print("\n".join(registry_lines(_intake)))
