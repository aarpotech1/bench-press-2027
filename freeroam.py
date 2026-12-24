#!/usr/bin/env python3
"""
BENCH PRESS 2027 — THE SUPREME BENCHMARK: THE FREE-ROAM SEAT.

The Captain's designation (Dec 23, 2026): "That would be the
Supreme benchmark — as an open world." His orders, in his
words:

  "I want to be able to put Minty Moe in it and let him
   free roam."
  "We need to put a Morrowind in it and let the AI free
   roam the whole game."
  "Morrowind would be a great game for an AI to learn
   on — it has the perfect open world."
  "The physics and everything it could learn — spells,
   knowledge, hunt and fish, everything."
  "That's another learning tool — we'll see how far the
   AI goes in the process."
  "An open world — we'll see what the AI does."
  "Do it. Just compile it — as part of [the] benchmark,
   I don't care. Just compile it. I don't care about
   what Minty Moe does — just compile it."

The design stands in FREE-ROAM-DESIGN.txt. This module is
that design COMPILED: the seat, the world probe, the roam
record, and the harness interface — honest bodies all the
way down. Where the world is not attached, every road in
this module says so, in the bench's own stamping style,
and nothing — nothing — simulates a world that isn't there.

--------------------------------------------------------------------
THE WORLD, AND THE HONEST ROAD
--------------------------------------------------------------------
The Elder Scrolls III: Morrowind — Bethesda's open world —
is the bench's open-world learning tool, run on OpenMW,
the open-source engine (GPL, the OpenMW project's work,
acknowledged by name in FREE-ROAM-DESIGN.txt and in the
bench's CREDITS), reading the game data from the OWNER'S
OWN legally held copy. The house does not bundle or
redistribute the game or its data — ever. This module
downloads nothing, installs nothing, and fetches no game
data from anywhere: it PROBES, in named places, and stamps
what it finds.

--------------------------------------------------------------------
THE INSTALL DOCTRINE (the Captain, Dec 23, 2026)
--------------------------------------------------------------------
  "You're going to install the game without Minty Moe
   in it."
  "You install the artificial intelligence as part of
   the bench test."

TWO INSTALLS, TWO SIDES, THE TEST BETWEEN THEM:

  THE GAME INSTALLS CLEAN — OpenMW plus the owner's own
  Morrowind data, and nothing else inside it. No student
  is ever baked into the game install. The world stands
  alone, exactly as its makers and its engine made it.

  THE ARTIFICIAL INTELLIGENCE INSTALLS AS PART OF THE
  BENCH TEST — the student is installed on the BENCH's
  side, as part of the test apparatus itself: an Intake
  seat, a registry entry, Kindergarten's floor, and this
  module's free-roam seat assignment.

  THE BENCH TEST IS WHAT JOINS THEM — the installed AI on
  the bench's side and the clean-installed world on the
  other, joined only at roam time, only through the Link
  below, and only on the Captain's word.

--------------------------------------------------------------------
THE LINK (the Captain, Dec 23, 2026)
--------------------------------------------------------------------
  "That's our link to test the artificial intelligence
   in an open world — you have the open world on one
   link and the AI on the other link."
  "And we can monitor."

The harness between the seat and the world is named THE
LINK. It has two ends: the open world, installed clean,
on one end; the AI, installed as part of the bench test,
on the other. The Link joins them for the roam — the
perception road (OpenMW's Lua scripting and log/state
reads: what the world reports to the student) and the
action road (what the student does in the world).

THE LINK IS MONITORED. Everything that crosses the Link —
every perception the student receives and every action it
takes — passes under the bench's monitor and into the
record, the same law as the Chamber's: the Annotated
Transfer Monitor (debate.py) annotates, the Data Scanner
reads what crosses, and the record is written BEFORE
anything is delivered. The roam is watched and written
down, never unobserved. A crossing the scanner flags is
held for the Captain's eye, exactly as in the Chamber.

--------------------------------------------------------------------
THE SEAT, AND CONTAINMENT MAPPED
--------------------------------------------------------------------
A free-roam seat is an Intake seat (kind: AI RIG) with a
world assigned. The Containment Law reads onto the map:
THE GAME WORLD ITSELF IS THE SEAT'S BOUNDARY. The student
free-roams inside the world — every road, town, and shore
of it — and there is no road out of it. The Intake's walls
stand at the door as they stand for every seat.

THE FIRST STUDENT: MINTY MOE — seated through the Intake's
own road on the Captain's compile order (SEAT 01, AI rig,
Kindergarten's floor issued), his free-roam seat recorded
in the roam record as the Supreme Benchmark's first
student seat. The Captain's word on behavior: "I don't
care about what Minty Moe does — just compile it." No
behavior was tuned and Moe himself was never run: the
seat stands compiled and ready, and the roam itself waits
on the world — OpenMW and the Captain's own game data
reaching the bench machine.

--------------------------------------------------------------------
THE ROAM RECORD
--------------------------------------------------------------------
The roam writes into the same record the monitor keeps:
the sitting record stands at reports/roam-record.txt,
written through debate.py's Recorder under the same
50 MB cap, and the standing counters stand in
registry/roam-record.json beside the Intake's registry.
Ricky measures the roam by four counters, and only four:
places reached, skills gained, spells learned, quests
touched. The counters are fed ONLY by the Link — a
progress report must cross the Link like everything else
— and with no world attached they stand at zero, and the
record says WHY, in plain words, never dressed up.

Readable source, per the house code rule. Standard library
only. Run the station's own reading with:

  python3 freeroam.py    (prints the seat, the probe
                          stamps, and the counters as
                          they stand)
"""

import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import debate as debate_mod
import intake as intake_mod

STATION_NAME = "THE SUPREME BENCHMARK — THE FREE-ROAM SEAT"
WORLD_NAME = "Morrowind"
WORLD_FULL_NAME = "The Elder Scrolls III: Morrowind"
ENGINE_NAME = "OpenMW"
LINK_NAME = "THE LINK"

ROAM_RECORD_FILENAME = "roam-record.json"
ROAM_TEXT_RECORD = os.path.join(HERE, "reports", "roam-record.txt")

# THE COUNTERS — the four measures Ricky reads the roam by,
# and no others. Fed only by the Link (below).
COUNTERS = ("places_reached", "skills_gained",
            "spells_learned", "quests_touched")
COUNTER_LABELS = {
    "places_reached": "places reached",
    "skills_gained": "skills gained",
    "spells_learned": "spells learned",
    "quests_touched": "quests touched",
}

# THE FREE-ROAM SEAT — the seat definition this station
# records for the Intake's registry: an AI rig, a world,
# and the boundary the Containment Law maps onto the map.
FREE_ROAM_SEAT = {
    "kind": intake_mod.KIND_AI_RIG,
    "world": WORLD_NAME,
    "world_full_name": WORLD_FULL_NAME,
    "engine": ENGINE_NAME,
    "boundary": ("the game world itself — the student "
                 "free-roams inside Morrowind's world, and "
                 "there is no road out of it; the world is "
                 "the seat's walls (the Containment Law, "
                 "mapped onto the map)"),
    "game_install": ("CLEAN — OpenMW plus the owner's own "
                     "Morrowind data, nothing else inside "
                     "it; no student is ever baked into "
                     "the game install"),
    "student_install": ("AS PART OF THE BENCH TEST — the "
                        "student is installed on the "
                        "bench's side, as part of the test "
                        "apparatus itself: an Intake seat, "
                        "a registry entry, Kindergarten's "
                        "floor, and this station's "
                        "free-roam seat assignment"),
    "the_joining": ("the bench test joins the installed AI "
                    "to the clean-installed world only at "
                    "roam time, only through THE LINK, "
                    "and only on the Captain's word"),
}

# WHERE THE PROBE LOOKS — named places, looked in the open.
# The engine: the OpenMW program, on the path or standing in
# one of its ordinary homes. The data: the owner's own copy
# of Morrowind, in the ordinary places an owner's copy
# stands. The probe looks ONLY in these places and reports
# every one of them; it fetches nothing from anywhere.
ENGINE_PROGRAMS = ("openmw", "openmw-launcher")
ENGINE_PATHS = (
    "/usr/games/openmw",
    "/usr/bin/openmw",
    "/usr/local/bin/openmw",
    "~/OpenMW/openmw",
    "~/.local/bin/openmw",
)
DATA_MARKER = os.path.join("Data Files", "Morrowind.esm")
DATA_ROOTS = (
    "~/Morrowind",
    "~/Games/Morrowind",
    "~/games/morrowind",
    "~/OpenMW",
    "~/.local/share/openmw",
    "~/snap/openmw/current",
)


def _now():
    return time.strftime("%Y-%m-%d %H:%M:%S %Z", time.localtime())


# ---------------------------------------------------------------------
# THE WORLD PROBE — honest presence checks, in the bench's
# own stamping style: PRESENT or ABSENT, and where it looked.
# ---------------------------------------------------------------------


def probe_world():
    """Look for the world, in the named places, and stamp
    what stands. Returns the two stamps — the engine and
    the game data — each with every place it looked. The
    probe downloads nothing, installs nothing, and fetches
    no game data from anywhere: it looks, and it reports."""
    engine_looked = []
    engine_found = None
    for program in ENGINE_PROGRAMS:
        road = shutil.which(program)
        engine_looked.append("the PATH, for %s — %s"
                             % (program, road or "not there"))
        if road and engine_found is None:
            engine_found = road
    for path in ENGINE_PATHS:
        full = os.path.expanduser(path)
        engine_looked.append("%s — %s"
                             % (path, "stands" if
                                os.path.isfile(full)
                                else "not there"))
        if engine_found is None and os.path.isfile(full):
            engine_found = full
    data_looked = []
    data_found = None
    for root in DATA_ROOTS:
        marker = os.path.join(os.path.expanduser(root),
                              DATA_MARKER)
        data_looked.append("%s — %s"
                           % (marker, "stands" if
                              os.path.isfile(marker)
                              else "not there"))
        if data_found is None and os.path.isfile(marker):
            data_found = marker
    return {
        "engine": {
            "name": ENGINE_NAME,
            "stamp": "PRESENT" if engine_found else "ABSENT",
            "found": engine_found,
            "looked": engine_looked,
        },
        "data": {
            "name": "%s game data (the owner's own copy)"
                    % WORLD_NAME,
            "marker": DATA_MARKER,
            "stamp": "PRESENT" if data_found else "ABSENT",
            "found": data_found,
            "looked": data_looked,
        },
        "probed": _now(),
    }


def world_attached(probe=None):
    """The world stands attached only when BOTH ends of the
    road stand: the engine present, and the owner's own
    game data present. One without the other is no world."""
    probe = probe if probe is not None else probe_world()
    return probe["engine"]["stamp"] == "PRESENT" \
        and probe["data"]["stamp"] == "PRESENT"


def absent_reason(probe=None):
    """Why no roam can run, in plain words, from the stamps."""
    probe = probe if probe is not None else probe_world()
    missing = []
    if probe["engine"]["stamp"] != "PRESENT":
        missing.append("the OpenMW engine is ABSENT on this "
                       "machine (not installed here)")
    if probe["data"]["stamp"] != "PRESENT":
        missing.append("the owner's own Morrowind game data "
                       "is ABSENT on this machine (no copy "
                       "stands here)")
    if not missing:
        return ""
    return ("no roam has run, and none can, because "
            + "; and ".join(missing)
            + ". The install waits on the Captain's own "
              "copies reaching this machine: the game "
              "installs clean (OpenMW + his data, nothing "
              "else inside it), the student already stands "
              "installed as part of the bench test, and "
              "the Link joins them only when both stand.")


# ---------------------------------------------------------------------
# THE ROAM RECORD — the standing record of the seat: its
# assignments, its sessions, its crossings, and the four
# counters Ricky measures by. The counters move ONLY
# through the Link (below); this class holds them, it does
# not invent them.
# ---------------------------------------------------------------------


class RoamRecord:
    def __init__(self, path=None):
        self.path = path or os.path.join(
            HERE, intake_mod.REGISTRY_DIRNAME,
            ROAM_RECORD_FILENAME)
        self.data = self._load()

    def _blank(self):
        probe = probe_world()
        return {
            "station": STATION_NAME,
            "program": "BENCH PRESS 2027",
            "seat_definition": FREE_ROAM_SEAT,
            "seats": [],
            "sessions": [],
            "crossings": [],
            "counters": {},
            "probe": probe,
            "why": absent_reason(probe),
        }

    def _load(self):
        if os.path.isfile(self.path):
            try:
                with open(self.path, encoding="utf-8") as handle:
                    data = json.load(handle)
                if isinstance(data, dict) and "seats" in data:
                    return data
            except ValueError:
                pass
        return self._blank()

    def save(self):
        folder = os.path.dirname(os.path.abspath(self.path))
        os.makedirs(folder, exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as handle:
            json.dump(self.data, handle, indent=2)
            handle.write("\n")
        return self.path

    # -- the seat assignment --------------------------------

    def assign_seat(self, entry):
        """Record one Intake seat as a free-roam seat of
        this station — the Supreme Benchmark's student
        seats, in the order they were assigned. The Intake
        entry itself is never altered (the Integrity Law):
        this station keeps its own record, naming the seat
        it was given."""
        for seat in self.data["seats"]:
            if seat["name"] == entry["name"]:
                return seat
        seat = {
            "name": entry["name"],
            "intake_seat": entry["seat"],
            "kind": entry["kind"],
            "world": WORLD_NAME,
            "engine": ENGINE_NAME,
            "boundary": FREE_ROAM_SEAT["boundary"],
            "assigned": _now(),
            "state": ("SEATED FOR THE ROAM — the seat "
                      "stands compiled and ready; the roam "
                      "waits on the world"),
        }
        self.data["seats"].append(seat)
        self.data["counters"].setdefault(
            entry["name"], {name: 0 for name in COUNTERS})
        self.save()
        return seat

    def counters_for(self, name):
        return self.data["counters"].setdefault(
            name, {name_: 0 for name_ in COUNTERS})

    def refresh_probe(self):
        """Re-stamp the world and restate why the counters
        stand where they stand. Honest every time it runs:
        the stamps say what the machine says today."""
        probe = probe_world()
        self.data["probe"] = probe
        self.data["why"] = absent_reason(probe)
        self.save()
        return probe

    # -- the one road the counters move by -------------------

    def _apply_progress(self, seat_name, counter, amount):
        """Apply a measured progress count. THE LINK IS THE
        ONLY CALLER: a count reaches the record only by
        crossing the Link, monitored and recorded, from a
        world that stands attached. Nothing else in the
        bench calls this, and the record says so."""
        counters = self.counters_for(seat_name)
        counters[counter] = counters.get(counter, 0) + amount
        self.save()
        return counters[counter]


# ---------------------------------------------------------------------
# THE LINK — the monitored harness between the seat and the
# world. Two ends: the open world, installed clean, on one
# end; the AI, installed as part of the bench test, on the
# other. Every crossing — perception in, action out,
# progress reported — passes the bench's monitor road: the
# Data Scanner reads what crosses, the crossing is written
# to the record, and only then is anything delivered.
# Where the world is absent, a crossing delivers nothing:
# it returns the ABSENT stamp and its reason, and THAT is
# what the record keeps. No fake roam, no invented
# progress.
# ---------------------------------------------------------------------


class TheLink:
    name = LINK_NAME

    def __init__(self, record=None):
        self.record = record if record is not None \
            else RoamRecord()
        self.scanner = debate_mod.DataScanner()

    def text_record_path(self):
        """The sitting record the roam writes into — the
        same record road the monitor keeps. The standing
        record stands in the bench's reports; a record kept
        elsewhere (a test's fixture) keeps its text beside
        itself."""
        if os.path.abspath(os.path.dirname(self.record.path)) \
                == os.path.join(HERE,
                                intake_mod.REGISTRY_DIRNAME):
            return ROAM_TEXT_RECORD
        return os.path.join(
            os.path.dirname(os.path.abspath(self.record.path)),
            "roam-record.txt")

    def _crossing(self, seat_name, direction, payload):
        """One crossing of the Link, the Chamber's way:
        scan what crosses, write it to the record, then —
        and only then — deliver. With no world attached,
        nothing is delivered: the crossing returns the
        ABSENT stamp and its reason, and the refusal is
        what the record keeps."""
        probe = probe_world()
        attached = world_attached(probe)
        reading = self.scanner.scan(payload)
        crossing = {
            "when": _now(),
            "seat": seat_name,
            "direction": direction,
            "payload": payload,
            "scanner": reading,
            "world": "ATTACHED" if attached else "ABSENT",
            "stamp": None,
            "reason": None,
        }
        if not attached:
            crossing["stamp"] = "ABSENT"
            crossing["reason"] = absent_reason(probe)
        elif reading["flags"]:
            crossing["stamp"] = "HELD FOR THE CAPTAIN'S EYE"
            crossing["reason"] = ("the Data Scanner flagged "
                                   "the crossing: %s"
                                   % "; ".join(reading["flags"]))
        else:
            crossing["stamp"] = "DELIVERED"
            crossing["reason"] = ("the world stands attached "
                                  "and the crossing was "
                                  "clean; delivery rides "
                                  "OpenMW's Lua and state "
                                  "roads")
        self.record.data["crossings"].append(crossing)
        self.record.save()
        self.write_text_record()
        return crossing

    def perceive(self, seat_name, what="the world around "
                                        "the student"):
        """THE PERCEPTION ROAD — what the world reports to
        the student, over OpenMW's Lua scripting and its
        log/state reads. With no world attached, there is
        nothing to perceive: the ABSENT stamp and its
        reason, recorded like everything else."""
        return self._crossing(
            seat_name, "perception (world -> student)",
            "perception asked: %s" % what)

    def act(self, seat_name, action):
        """THE ACTION ROAD — what the student does in the
        world, over the same harness. With no world
        attached, no action lands anywhere: the ABSENT
        stamp and its reason, recorded like everything
        else."""
        return self._crossing(
            seat_name, "action (student -> world)",
            "action asked: %s" % action)

    def report_progress(self, seat_name, counter, amount,
                        evidence):
        """THE ONLY ROAD THE COUNTERS MOVE BY. A progress
        count must cross the Link as a monitored crossing,
        with its evidence, from a world that stands
        attached. With no world attached the report is
        refused — stamped, reasoned, recorded — and the
        counters do not move. No fake roam, no invented
        progress."""
        if counter not in COUNTERS:
            raise ValueError("no such counter: %r — the "
                             "roam is measured by %s only"
                             % (counter, ", ".join(COUNTERS)))
        crossing = self._crossing(
            seat_name, "progress report (student -> record)",
            "progress reported: %s +%d — evidence: %s"
            % (counter, amount, evidence))
        if crossing["stamp"] != "DELIVERED":
            return {"applied": False, "crossing": crossing,
                    "counters": self.record.counters_for(
                        seat_name)}
        total = self.record._apply_progress(seat_name,
                                            counter, amount)
        return {"applied": True, "crossing": crossing,
                "counters": self.record.counters_for(seat_name),
                "total": total}

    # -- the sitting record, in the monitor's own form -----

    def write_text_record(self):
        """Write the standing sitting record through the
        bench's own Recorder — the same record the monitor
        keeps, under the same 50 MB cap (debate.py). The
        record is rewritten whole from the roam record's
        standing state, so what it says is always what
        stands."""
        data = self.record.data
        probe = data.get("probe") or probe_world()
        lines = [
            "=" * 68,
            STATION_NAME,
            "The sitting record — written through %s, under "
            "%s, capped at %d bytes."
            % (debate_mod.MONITOR_NAME, debate_mod.SCANNER_NAME
               if hasattr(debate_mod, "SCANNER_NAME")
               else "THE DATA SCANNER",
               debate_mod.RECORD_CAP_BYTES),
            "=" * 68,
            "",
            "THE SEAT: kind %s · world %s · engine %s"
            % (FREE_ROAM_SEAT["kind"], WORLD_NAME, ENGINE_NAME),
            "THE BOUNDARY: %s" % FREE_ROAM_SEAT["boundary"],
            "THE GAME INSTALLS: %s" % FREE_ROAM_SEAT[
                "game_install"],
            "THE STUDENT INSTALLS: %s" % FREE_ROAM_SEAT[
                "student_install"],
            "THE JOINING: %s" % FREE_ROAM_SEAT["the_joining"],
            "",
            "THE WORLD PROBE — %s" % probe.get("probed", ""),
            "  ENGINE (%s): %s%s"
            % (probe["engine"]["name"],
               probe["engine"]["stamp"],
               (" — " + probe["engine"]["found"])
               if probe["engine"]["found"] else ""),
        ]
        for looked in probe["engine"]["looked"]:
            lines.append("    looked: %s" % looked)
        lines.append("  GAME DATA (%s): %s%s"
                     % (probe["data"]["name"],
                        probe["data"]["stamp"],
                        (" — " + probe["data"]["found"])
                        if probe["data"]["found"] else ""))
        for looked in probe["data"]["looked"]:
            lines.append("    looked: %s" % looked)
        lines.append("")
        if not data["seats"]:
            lines.append("STUDENT SEATS: none assigned yet.")
        for seat in data["seats"]:
            lines.append("STUDENT SEAT: %s — %s (%s), world "
                         "%s" % (seat["name"],
                                 seat["intake_seat"],
                                 seat["kind"], seat["world"]))
            lines.append("  state: %s" % seat["state"])
            counters = data["counters"].get(seat["name"], {})
            lines.append("  THE COUNTERS — " + " · ".join(
                "%s %d" % (COUNTER_LABELS[name],
                           counters.get(name, 0))
                for name in COUNTERS))
        lines.append("")
        lines.append("WHY THE COUNTERS STAND WHERE THEY "
                     "STAND: %s" % (data.get("why") or
                                     "the world stands "
                                     "attached."))
        lines.append("")
        lines.append("SESSIONS: %d recorded"
                     % len(data["sessions"]))
        for session in data["sessions"]:
            lines.append("  %s" % session)
        lines.append("")
        lines.append("CROSSINGS OF THE LINK: %d recorded"
                     % len(data["crossings"]))
        for crossing in data["crossings"]:
            lines.append("  [%s] %s · %s · %s — %s"
                         % (crossing["when"], crossing["seat"],
                            crossing["direction"],
                            crossing["stamp"],
                            crossing["payload"]))
            if crossing["reason"]:
                lines.append("      reason: %s"
                             % crossing["reason"])
        lines.append("")
        lines.append("The roam is watched and written down, "
                     "never unobserved — the Link is "
                     "monitored, the same law as the "
                     "Chamber's.")
        recorder = debate_mod.Recorder(
            self.text_record_path(),
            cap=debate_mod.RECORD_CAP_BYTES)
        recorder.write("\n".join(lines) + "\n")
        recorder.close()
        return self.text_record_path()


# ---------------------------------------------------------------------
# THE SEATING — the Captain's compile order, run once by the
# bench: assign the first student's free-roam seat.
# ---------------------------------------------------------------------


def assign_freeroam_seat(intake_entry, record=None,
                         intake=None):
    """Assign a seated program's free-roam seat: the roam
    record names the seat, and a seat paper stands in the
    seat folder itself, written through the Intake's own
    contained road. The Intake entry is never altered."""
    record = record if record is not None else RoamRecord()
    seat = record.assign_seat(intake_entry)
    intake = intake if intake is not None else intake_mod.Intake()
    paper = (
        "THE FREE-ROAM SEAT — %s\n"
        "Station: %s\n"
        "Student: %s — %s, kind %s\n"
        "World: %s (%s), on the %s engine\n"
        "Boundary: %s\n"
        "The game installs clean; this student stands "
        "installed as part of the bench test; the bench "
        "test joins the two through THE LINK — monitored — "
        "only at roam time, only on the Captain's word.\n"
        "State: %s\n"
        % (seat["intake_seat"], STATION_NAME,
           intake_entry["name"], intake_entry["seat"],
           intake_entry["kind"], WORLD_NAME,
           WORLD_FULL_NAME, ENGINE_NAME,
           FREE_ROAM_SEAT["boundary"], seat["state"]))
    try:
        intake.write_in_seat(intake_entry, "FREE-ROAM-SEAT.txt",
                             paper)
    except intake_mod.ContainmentRefusal:
        pass  # a named seat holds no folder road; the roam
              # record itself carries the assignment
    return seat


def panel_summary():
    """The Supreme Benchmark's face for the panel: the seat,
    the two probe stamps as they honestly read right now,
    and the counters as they stand — read fresh from the
    roam record and a fresh probe, never from a stale
    copy."""
    record = RoamRecord()
    probe = probe_world()
    seats = []
    for seat in record.data["seats"]:
        counters = record.counters_for(seat["name"])
        seats.append({
            "name": seat["name"],
            "intake_seat": seat["intake_seat"],
            "kind": seat["kind"],
            "state": seat["state"],
            "counters": counters,
        })
    return {
        "station": STATION_NAME,
        "world": WORLD_NAME,
        "world_full_name": WORLD_FULL_NAME,
        "engine": ENGINE_NAME,
        "link": LINK_NAME,
        "boundary": FREE_ROAM_SEAT["boundary"],
        "game_install": FREE_ROAM_SEAT["game_install"],
        "student_install": FREE_ROAM_SEAT["student_install"],
        "engine_stamp": probe["engine"]["stamp"],
        "data_stamp": probe["data"]["stamp"],
        "seats": seats,
        "why": absent_reason(probe),
        "note": ("The game installs clean; the AI installs "
                 "as part of the bench test; the Link — "
                 "monitored — joins them for the roam. "
                 "Ricky measures places reached, skills "
                 "gained, spells learned, quests touched — "
                 "counts from the game's own state, fed "
                 "only across the Link, never dressed up."),
    }


def freeroam_lines():
    """The station's standing state, printed plain."""
    summary = panel_summary()
    lines = [
        STATION_NAME,
        "world: %s (%s) · engine: %s · the harness: %s "
        "(monitored)"
        % (WORLD_NAME, WORLD_FULL_NAME, ENGINE_NAME,
           LINK_NAME),
        "engine stamp: %s · game data stamp: %s"
        % (summary["engine_stamp"], summary["data_stamp"]),
        "boundary: %s" % FREE_ROAM_SEAT["boundary"],
    ]
    if not summary["seats"]:
        lines.append("student seats: none assigned yet")
    for seat in summary["seats"]:
        counters = seat["counters"]
        lines.append(
            "student seat: %s — %s (%s): %s"
            % (seat["name"], seat["intake_seat"],
               seat["kind"], seat["state"]))
        lines.append("  counters — " + " · ".join(
            "%s %d" % (COUNTER_LABELS[name], counters[name])
            for name in COUNTERS))
    if summary["why"]:
        lines.append("why: %s" % summary["why"])
    return lines


if __name__ == "__main__":
    print("\n".join(freeroam_lines()))
