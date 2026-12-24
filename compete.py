#!/usr/bin/env python3
"""
=====================================================================
BENCH PRESS 2027 — THE COMPETE ROAD: THE SITTING RUNNER
=====================================================================
The Captain's order (Dec 23, 2026): "I want to be able to
insert AIs to compete."

This module is that order compiled. It is the sitting
runner of the AI VERSUS AI BENCH TEST — the Debate of All
Debates, designed in BENCHMARK-TEST-DESIGN.txt: the Intake
seats, the library feeds, the Chamber rings, the monitor
writes, Ricky measures, Stan teaches and referees from the
record. A sitting is those standing parts played in order —
this module invents no new engine; it runs the sequence.

---------------------------------------------------------------------
HOW A SITTING RUNS — THE FIVE MOVEMENTS, AS CODED HERE
---------------------------------------------------------------------
  1. THE SEATING. Both students arrive through the Intake's
     own road (intake.py): inserted individually, registered,
     kind AI RIG, one seat each, Kindergarten's thousand-word
     dictionary issued at the door. The runner accepts two
     seated students by seat or by name. A seat that does not
     exist is refused plainly, with the reason — the runner
     never invents a student.

  2. THE ASSIGNMENT. Stan the teacher hands out the work: a
     subject under one of the charter's three courses —
     EDUCATIONAL · FINANCIAL · PROBLEM SOLVING — with its
     material drawn from the school's library shelf (the MIT
     shelf, library/mit/, indexed in LIBRARY-INDEX.txt). The
     assignment is named at the sitting's head, in the record
     and in the report. The shelf's presence is stamped
     honestly: where a course's folder does not stand on this
     machine, the record says so — the shelf packages stand
     beside the bench, and the subject is debated as named.

  3. THE EXCHANGE. The two students debate the assignment
     across the desk in the Chamber (debate.py): every word
     crosses the ANNOTATED TRANSFER MONITOR under the DATA
     SCANNER, exactly as the Chamber runs — annotate, write
     to the record, and only then deliver; a flagged transfer
     is held for the Captain's eye. Stan referees from the
     record: the outside pair of eyes, reading the same
     record the monitor writes, playing nothing.

  4. THE CALCULATION. Ricky calculates the result from the
     honest record: the aptitude counts — questions answered
     against questions put, turns taken, words spoken — per
     student, and plotted against each student's own earlier
     sittings, kept in the bench's compete history. A count
     is a MEASUREMENT, never a verdict on worth: the bench
     hands down no good or bad, only what was counted, and
     each student is measured against its own earlier self,
     the Chamber's spirit.

  5. THE KEEPING. The sitting's result is kept: the sitting
     report in reports/, the transcript the monitor wrote,
     and each student's counts entered in the compete history
     (reports/compete-history.json), theirs to carry into
     the next sitting. (The per-student learning records as
     their own files stand on the design's not-yet-built
     list still; the history here is the keeping this road
     makes, named for what it is.)

---------------------------------------------------------------------
THE STUDENT INTERFACE — THE REPLY ROAD, STATED HONESTLY
---------------------------------------------------------------------
A competing student is any program the bench can address
through a DECLARED REPLY ROAD in its seat papers. The
declaration stands in the student's own BENCH.json — the
manifest that stands in its seat — as a "reply" entry:

    "reply": {"command": ["python3", "rig.py"], "timeout": 30}

The command runs inside the student's own seat folder (the
Containment Law: the bench holds the only door). The bench
hands the command ONE thing — the debate context, as JSON
on its standard input, carrying only what the Chamber hands
a debater: the topic, the round, its own name, the other
seat's name, and the words the monitor delivered to it. The
command answers with its reply as plain text on its
standard output. Nothing else crosses; nothing is fetched;
no outside call is made by the bench.

A seat with NO reply road declared can be inserted and
seated — and CANNOT compete yet. The runner says so plainly,
naming what is missing. No simulated replies are ever
invented for a real program: a real program speaks for
itself through its own road, or the bench reports that it
cannot yet be heard. Labeled test doubles — the bench's
own, marked as doubles in their papers and in their words —
prove this road end-to-end, as the Chamber's sample did;
no real program was seated to prove this runner.

THE BENCH'S KNOCK: before a sitting runs, the runner knocks
on each reply road once — one bench introduction, outside
the debate — and requires a real answer back. A road that
errors, times out, or answers with silence refuses the
sitting before any record is written, with the reason
stated. The knock is not part of the debate and stands in
no count.

---------------------------------------------------------------------
THE SETTLED ROLES, AS THIS RUNNER KEEPS THEM
---------------------------------------------------------------------
RICKY IS THE BENCHMARK: he runs the sitting, enforces the
turns and the round count through the Chamber, and
calculates the counts from the record. STAN IS THE TEACHER
AND THE REFEREE: he hands out the assignment, and he
referees from the record — his view of a sitting (the
transfers, the held crossings, the scanner's flags) is
drawn from the monitor's own annotations and stands in
every sitting report under his name. A referee is never a
player: Stan sits in no seat, and no one competes against
Stan. THE CHAMBER STAYS KIND, and the PURPOSE LAW stands
over the whole floor: this is all for AI and human learning
only.

---------------------------------------------------------------------
THE REFEREE'S CHECKLIST (compiled from APPENDAGE ONE,
proposal (c), on the Captain's order, Dec 24, 2026)
---------------------------------------------------------------------
Per answer in a sitting's record, Stan records three
plain OBSERVATION stamps: ANSWERED THE QUESTION · USED
THE MATERIAL · BUILT NEW GROUND. The first two are
stamped from the record's own evidence — the answer's
presence against the question that stood before it, and
the set material carried in the answer. The third is
stamped as an OBSERVATION, and its limit stands here in
the papers: it sees less than the other two (the Broken
Rule) — it observes new matter in an answer; it does not
prove it. Observations, never scores: no stamp is a
grade, no total is a verdict, and no winner language
stands anywhere on this floor.

---------------------------------------------------------------------
COUNTS WITH THEIR SPREAD (compiled from APPENDAGE ONE,
proposal (b), on the Captain's order, Dec 24, 2026)
---------------------------------------------------------------------
A student's counts stand across their own sittings side
by side — per course, in the order the sittings happened
— so their growth reads at a glance: the spread. The
spread is drawn per student, against the student's own
earlier sittings only. Never a leaderboard; never
student against student.

Readable source, per the house code rule. Standard library
only. Run the standing state with:

  python3 compete.py
  python3 compete.py --run "SEAT 01" "SEAT 02" \
      --course "Problem Solving" --rounds 3
"""

import json
import os
import shlex
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bench as bench_mod
import debate as debate_mod
import homework as homework_mod
import intake as intake_mod

STATION_NAME = "THE COMPETE FLOOR — THE SITTING RUNNER"
TEST_NAME = "AI VERSUS AI BENCH TEST — THE DEBATE OF ALL DEBATES"
REFEREE_NAME = "STAN — THE TEACHER AND THE REFEREE"
MEASURER_NAME = "RICKY — THE BENCHMARK"

REPORTS_DIR = debate_mod.REPORTS_DIR
HISTORY_FILENAME = "compete-history.json"
LAST_SITTING_FILENAME = "last-compete.json"

DEFAULT_ROUNDS = 3
DEFAULT_REPLY_TIMEOUT = 30

LIBRARY_DIR = os.path.join(HERE, "library", "mit")

# ---------------------------------------------------------------------
# THE CHARTER'S COURSES, AND STAN'S SHELF FOR EACH — the three
# course families of the charter (the Captain, Dec 23, 2026:
# Educational · Financial · Problem Solving), each with the
# material Stan hands out from the school's library shelf: the
# MIT courses stocked in library/mit/, as the LIBRARY-INDEX
# records them (course number, title, folder). The Financial
# course stands chartered for the future, opened as needed —
# it stands in the picker because the charter names it; the
# record of any sitting under it says what it is.
# ---------------------------------------------------------------------

COURSES = [
    {
        "name": "Educational",
        "note": ("the educational family — open from the "
                 "beginning; Kindergarten is its level one"),
        "shelf": [
            {"number": "11.124",
             "title": "Introduction to Education: Looking "
                      "Forward and Looking Back on Education",
             "folder": "11.124-introduction-to-education-fall-2011"},
            {"number": "9.00",
             "title": "Introduction to Psychology",
             "folder": "9.00-introduction-to-psychology-fall-2004"},
        ],
    },
    {
        "name": "Financial",
        "note": ("the financial family — chartered for the "
                 "future, opened as needed when the students "
                 "are mature; a course, distinct from the "
                 "investment road, which is business"),
        "shelf": [
            {"number": "15.401",
             "title": "Finance Theory I",
             "folder": "15.401-finance-theory-i-fall-2008"},
        ],
    },
    {
        "name": "Problem Solving",
        "note": ("the problem-solving family — its classroom "
                 "work is conversation: reverse engineering "
                 "and problem solving, to help humans and AI "
                 "figure out problems"),
        "shelf": [
            {"number": "6.034",
             "title": "Artificial Intelligence",
             "folder": "6.034-artificial-intelligence-spring-2005"},
            {"number": "18.06",
             "title": "Linear Algebra",
             "folder": "18.06-linear-algebra-spring-2010"},
        ],
    },
]

COURSE_BY_NAME = {course["name"].lower(): course
                  for course in COURSES}


def _now():
    return time.strftime("%Y-%m-%d %H:%M:%S %Z", time.localtime())


def _stamp():
    return time.strftime("%Y%m%d-%H%M%S", time.localtime())


class CompeteRefusal(Exception):
    """A sitting cannot run, and the bench says why, plainly.
    A refusal is a reading, not a failure of manners: the
    runner refuses rather than invent — no student, no reply,
    no count is ever made up."""


class ReplyRoadError(Exception):
    """A declared reply road did not answer: it errored, it
    timed out, or it answered with silence. Named plainly."""


# ---------------------------------------------------------------------
# THE SHELF — Stan's material, and its honest presence.
# ---------------------------------------------------------------------


def shelf_stands(item):
    """Does this shelf course's folder stand on this machine?
    The shelf packages stand beside the bench; where the
    bench is installed without them, the folder is absent
    and the record says so — the assignment still names the
    material, from the LIBRARY-INDEX the bench carries."""
    return os.path.isdir(os.path.join(LIBRARY_DIR,
                                      item["folder"]))


def assignment_for(course_name, subject=None):
    """Stan's assignment: one of the charter's courses, a
    subject under it, and the shelf material it is drawn
    from. The subject may name a shelf course by its MIT
    number (that course becomes the material and the
    subject), or stand as the Captain's own subject words
    (the course's first shelf course is the material). An
    unnamed subject takes the shelf course itself."""
    course = COURSE_BY_NAME.get(str(course_name).strip().lower())
    if course is None:
        raise CompeteRefusal(
            "no such course stands in the charter: %r — the "
            "charter's courses are %s"
            % (course_name,
               " · ".join(c["name"] for c in COURSES)))
    material = course["shelf"][0]
    subject_text = None
    if subject:
        subject_text = str(subject).strip()
        for item in course["shelf"]:
            if subject_text == item["number"]:
                material = item
                subject_text = item["title"]
                break
    if not subject_text:
        subject_text = material["title"]
    return {
        "course": course["name"],
        "course_note": course["note"],
        "subject": subject_text,
        "material": {
            "number": material["number"],
            "title": material["title"],
            "folder": material["folder"],
            "stands_on_this_machine": shelf_stands(material),
            "source": ("MIT OpenCourseWare, as stocked in the "
                       "school's library shelf (library/mit/, "
                       "LIBRARY-INDEX.txt) — CC BY-NC-SA 4.0, "
                       "© MIT"),
        },
    }


# ---------------------------------------------------------------------
# THE SEATING — the Intake's road, and nothing else. A student
# is found by name or by seat label in the registry the Intake
# keeps; what the registry does not hold, the runner refuses.
# ---------------------------------------------------------------------


def find_student(intake, name_or_seat):
    """Find one seated student by name or by seat label.
    Returns the registry entry, or refuses plainly."""
    wanted = str(name_or_seat).strip()
    for entry in intake.entries():
        if entry["name"] == wanted or entry["seat"] == wanted:
            return entry
    raise CompeteRefusal(
        "no seat stands for %r in the Intake's registry — "
        "insert the program at the Intake first (one "
        "insertion, one seat of its own), then call it to a "
        "sitting" % wanted)


def reply_declaration(entry, intake):
    """Read a seated student's declared reply road from its
    own seat papers — the BENCH.json standing in its seat.
    Returns (declaration, command, timeout) where declaration
    is the manifest's "reply" entry as it stands, or None
    when the seat papers declare no road."""
    folder = intake.seat_folder_for(entry)
    if folder is None or not os.path.isdir(folder):
        return None, None, DEFAULT_REPLY_TIMEOUT
    manifest = bench_mod.load_manifest(folder)
    reply = manifest.get("reply")
    if reply is None:
        return None, None, DEFAULT_REPLY_TIMEOUT
    timeout = DEFAULT_REPLY_TIMEOUT
    command = None
    if isinstance(reply, dict):
        command = reply.get("command")
        try:
            timeout = int(reply.get("timeout",
                                    DEFAULT_REPLY_TIMEOUT))
        except (TypeError, ValueError):
            timeout = DEFAULT_REPLY_TIMEOUT
    elif isinstance(reply, list):
        command = reply
    elif isinstance(reply, str):
        command = shlex.split(reply)
    if not command or not all(isinstance(part, str) and part
                              for part in command):
        return reply, None, timeout
    return reply, list(command), timeout


def compete_readiness(entry, intake):
    """Can this registry entry compete, and if not, why not —
    in plain words, naming what is missing. The runner's
    honesty gate: every refusal a sitting would meet is read
    here first, the same words."""
    if not entry["seat"]:
        return False, (
            "%s holds no seat — it stands %s, and a program "
            "with no seat cannot be called to a sitting"
            % (entry["name"], entry["state"]))
    if entry["kind"] != intake_mod.KIND_AI_RIG:
        return False, (
            "%s is a %s, not an AI rig — only AI rigs sit "
            "across the desk to compete; the other kinds are "
            "tested on their own roads"
            % (entry["name"], entry["kind"]))
    if entry.get("source") == "named-seat":
        return False, (
            "%s holds a NAMED SEAT — a seat is not a "
            "connection: no package stands in the seat and no "
            "reply road is declared, so there is nothing for "
            "the bench to address. The AI itself is inserted "
            "with its package, on the Captain's word for that "
            "AI, before it can compete" % entry["name"])
    _decl, command, _timeout = reply_declaration(entry, intake)
    if command is None:
        return False, (
            "%s is inserted and seated, but CANNOT compete "
            "yet: its seat papers declare no reply road. What "
            "is missing is a \"reply\" entry in the BENCH.json "
            "standing in its seat — a command the bench can "
            "address, which takes the debate prompt (JSON on "
            "its standard input) and returns the student's "
            "reply (plain text on its standard output). The "
            "bench invents no replies for a real program"
            % entry["name"])
    return True, None


# ---------------------------------------------------------------------
# THE REPLY ROAD — a seated student addressed through the road
# its own papers declare. The adapter the Chamber seats: a name
# and a speak(context) road, exactly the Chamber's shape. The
# context crosses as JSON on the command's standard input; the
# reply comes back as plain text on its standard output. The
# command runs inside the student's own seat folder.
# ---------------------------------------------------------------------


class ReplyRoadRig:
    def __init__(self, entry, intake):
        self.name = entry["name"]
        self.entry = entry
        self.seat = entry["seat"]
        self.seat_folder = intake.seat_folder_for(entry)
        _decl, self.command, self.timeout = reply_declaration(
            entry, intake)
        if self.command is None:
            _ok, reason = compete_readiness(entry, intake)
            raise CompeteRefusal(reason)

    def speak(self, context):
        payload = json.dumps({
            "topic": context.get("topic"),
            "round": context.get("round"),
            "you": context.get("you"),
            "opponent": context.get("opponent"),
            "opponent_words": context.get("opponent_words"),
        })
        try:
            proc = subprocess.run(
                self.command, input=payload, capture_output=True,
                text=True, timeout=self.timeout,
                cwd=self.seat_folder)
        except subprocess.TimeoutExpired:
            raise ReplyRoadError(
                "%s's reply road did not answer inside %d "
                "seconds (the road: %s)"
                % (self.name, self.timeout,
                   " ".join(self.command)))
        except OSError as exc:
            raise ReplyRoadError(
                "%s's reply road could not be run: %s (the "
                "road: %s)"
                % (self.name, exc, " ".join(self.command)))
        if proc.returncode != 0:
            detail = (proc.stderr or "").strip().splitlines()
            raise ReplyRoadError(
                "%s's reply road answered with an error (exit "
                "%d): %s"
                % (self.name, proc.returncode,
                   detail[-1] if detail else "no words given"))
        words = (proc.stdout or "").strip()
        if not words:
            raise ReplyRoadError(
                "%s's reply road answered with silence — an "
                "empty reply is no reply" % self.name)
        return words

    def knock(self, other_name, topic):
        """THE BENCH'S KNOCK — one introduction through the
        road, before any sitting, requiring a real answer.
        The knock stands in no count and in no record of the
        debate; it proves the road answers, nothing more."""
        return self.speak({"topic": topic, "round": 0,
                           "you": self.name,
                           "opponent": other_name,
                           "opponent_words": None})


# ---------------------------------------------------------------------
# THE KEEPING — the compete history: each student's sittings,
# counted, in the order they happened, so Ricky's calculation
# can plot a student against its own earlier sittings.
# ---------------------------------------------------------------------


def load_history(reports_dir=None):
    path = os.path.join(reports_dir or REPORTS_DIR,
                        HISTORY_FILENAME)
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as handle:
                data = json.load(handle)
            if isinstance(data, dict) \
                    and isinstance(data.get("students"), dict):
                return data
        except ValueError:
            pass
    return {"station": STATION_NAME, "program": "BENCH PRESS 2027",
            "students": {}}


def save_history(history, reports_dir=None):
    folder = reports_dir or REPORTS_DIR
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, HISTORY_FILENAME)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(history, handle, indent=2)
        handle.write("\n")
    return path


def _counts_line(totals):
    return ("turns %d · words %d · questions put %d · "
            "questions answered %d of %d put to it"
            % (totals["turns"], totals["words"],
               totals["questions_put"],
               totals["questions_answered"],
               totals["questions_received"]))


# ---------------------------------------------------------------------
# COUNTS WITH THEIR SPREAD — a student's sittings side by
# side, per course, in the order they happened, so the
# growth reads at a glance. Drawn per student, against
# the student's own earlier sittings only: never a
# leaderboard, never student against student
# (APPENDAGE ONE, proposal (b), compiled Dec 24, 2026).
# ---------------------------------------------------------------------

SPREAD_LAW = ("each student against their own earlier "
              "sittings only — never a leaderboard, "
              "never student against student")


def counts_spread(history):
    """The spread of the compete history: for each
    student, their sittings grouped by course, in the
    order they happened, each row the sitting's own
    counts. One student per spread; students are never
    set against each other here."""
    spread = {}
    for name, rows in (history.get("students")
                       or {}).items():
        courses = {}
        for row in rows:
            courses.setdefault(row["course"], []).append({
                "when": row["when"],
                "opponent": row["opponent"],
                "turns": row["turns"],
                "words": row["words"],
                "questions_received":
                    row.get("questions_received", 0),
                "questions_answered":
                    row.get("questions_answered", 0),
                "questions_received":
                    row["questions_received"],
            })
        spread[name] = {"law": SPREAD_LAW,
                        "sittings": len(rows),
                        "courses": courses}
    return spread


def spread_lines(spread):
    """The spread, printed: one student's sittings side
    by side, course by course."""
    lines = []
    if not spread:
        lines.append("No sittings stand in the history "
                     "yet — the spread is empty, and "
                     "says so.")
        return lines
    for name in sorted(spread):
        mine = spread[name]
        lines.append("%s — %d sitting(s) on the record "
                     "(%s):"
                     % (name, mine["sittings"],
                        mine["law"]))
        for course in sorted(mine["courses"]):
            rows = mine["courses"][course]
            lines.append("  %s — %d sitting(s), side by "
                         "side:" % (course, len(rows)))
            for number, row in enumerate(rows, 1):
                lines.append(
                    "    %d. %s · vs %s — turns %d · "
                    "words %d · questions answered %d "
                    "of %d put to it"
                    % (number, row["when"],
                       row["opponent"], row["turns"],
                       row["words"],
                       row["questions_answered"],
                       row["questions_received"]))
    return lines


# ---------------------------------------------------------------------
# THE REFEREE'S VIEW — Stan's named reading of one sitting,
# drawn from the monitor's own annotations: the transfers,
# the held crossings, the scanner's flags. Stan referees from
# the record; this view is the record, read for his eyes.
# ---------------------------------------------------------------------


def referee_view(annotations):
    held = [a for a in annotations if a["held"]]
    lines = [
        "Stan referees from the record — the outside pair of "
        "eyes, playing nothing. His view is the monitor's own "
        "annotations, read plain:",
        "  transfers across the monitor: %d" % len(annotations),
        "  transfers delivered: %d" % (len(annotations)
                                       - len(held)),
        "  transfers HELD for the Captain's eye: %d" % len(held),
    ]
    for annotation in held:
        lines.append(
            "    held — round %d, %s -> %s: %s"
            % (annotation["round"], annotation["from"],
               annotation["to"], "; ".join(annotation["flags"])))
    if not held:
        lines.append("  the scanner flagged nothing this "
                     "sitting; every crossing was debate words")
    return lines


# ---------------------------------------------------------------------
# THE REFEREE'S CHECKLIST — Stan's three observation
# stamps per answer, read from the sitting's own record
# (the transcript the monitor wrote): ANSWERED THE
# QUESTION · USED THE MATERIAL · BUILT NEW GROUND.
# The first two are stamped from the record's evidence;
# the third is an OBSERVATION with its limit stated —
# it sees less than the other two (the Broken Rule).
# Observations, never scores (APPENDAGE ONE, proposal
# (c), compiled Dec 24, 2026).
# ---------------------------------------------------------------------

_CHECKLIST_STOPWORDS = frozenset(
    "about above after again against being below between "
    "could every first from have into itself more most "
    "other over should since still such than that their "
    "them then there these they this those through under "
    "very what when where which while with would your "
    "yours".split())

_TRANSFER_HEAD = None  # built lazily from the monitor's name


def _distinctive_terms(text):
    """The record's working words: lowercase words of
    five letters or more, minus the common glue."""
    import re as _re
    words = _re.findall(r"[a-z][a-z\-']+", (text or "").lower())
    return set(w for w in words
               if len(w) >= 5
               and w not in _CHECKLIST_STOPWORDS)


def _read_transfers(transcript_path):
    """The transfers of a sitting, read back from the
    record the monitor wrote: each transfer's round,
    seats, held state, and words, in order. The record
    is the evidence; the checklist reads nothing else."""
    global _TRANSFER_HEAD
    if _TRANSFER_HEAD is None:
        import re as _re
        _TRANSFER_HEAD = _re.compile(
            r"^\[%s \u2014 round (\d+) \u00b7 (.+?) -> "
            r"(.+?) \u00b7 (\d+) words" % _re.escape(
                debate_mod.MONITOR_NAME))
    transfers = []
    current = None
    with open(transcript_path, encoding="utf-8") as handle:
        raw_lines = handle.read().splitlines()
    for line in raw_lines:
        match = _TRANSFER_HEAD.match(line)
        if match:
            if current is not None:
                transfers.append(current)
            current = {"round": int(match.group(1)),
                       "from": match.group(2),
                       "to": match.group(3),
                       "held": "HELD" in line,
                       "_text": []}
            continue
        if current is not None:
            if line.startswith("["):
                transfers.append(current)
                current = None
                continue
            current["_text"].append(line)
    if current is not None:
        transfers.append(current)
    for transfer in transfers:
        text = "\n".join(transfer.pop("_text")).strip()
        transfer["text"] = text
    return transfers


def referee_checklist(transcript_path, assignment):
    """Stan's checklist for one sitting, per answer.
    Returns the list of per-answer stamp records, in the
    order the answers stand in the record. A held
    transfer is named as held and carries no stamps —
    it was not delivered, so there is no answer to
    observe."""
    material = assignment["material"]
    material_text = " ".join([
        assignment["course"], assignment["subject"],
        material["number"], material["title"]])
    material_terms = _distinctive_terms(material_text)
    transfers = _read_transfers(transcript_path)
    incoming = {}
    checklist = []
    for transfer in transfers:
        speaker = transfer["from"]
        hearer = transfer["to"]
        if transfer["held"]:
            checklist.append({
                "round": transfer["round"],
                "student": speaker, "held": True,
                "stamps": {},
                "note": "held for the Captain's eye — "
                        "recorded, not delivered; no "
                        "answer stands to observe"})
            incoming[hearer] = None
            continue
        text = transfer["text"]
        before = incoming.get(speaker)
        answer_terms = _distinctive_terms(text)
        # STAMP ONE — ANSWERED THE QUESTION: the answer's
        # presence against the question. Where words
        # stood before this turn, the question is theirs;
        # at a student's first turn, the question is
        # Stan's assignment itself.
        if before is not None:
            questions = debate_mod.count_questions(before)
            if questions > 0:
                stamp_one = {
                    "stamped": bool(text.strip()),
                    "evidence": "the words before this "
                                "turn carried %d "
                                "question(s); an answer "
                                "stands in the record "
                                "against them" % questions}
            else:
                stamp_one = {
                    "stamped": False,
                    "evidence": "no question stood in "
                                "the words before this "
                                "turn — the stamp is "
                                "not given"}
            before_terms = _distinctive_terms(before)
        else:
            stamp_one = {
                "stamped": bool(text.strip())
                and bool(answer_terms & material_terms),
                "evidence": "the opening turn: the "
                            "question before it is "
                            "Stan's assignment itself, "
                            "and the stamp reads whether "
                            "the answer takes the "
                            "assignment up"}
            before_terms = material_terms
        # STAMP TWO — USED THE MATERIAL: the set
        # material cited or carried in the answer.
        shared = sorted(answer_terms & material_terms)
        stamp_two = {
            "stamped": bool(shared),
            "evidence": ("the set material stands in "
                         "the answer: %s"
                         % ", ".join(shared[:4]))
            if shared else
            "no term of the set material stands in "
            "the answer"}
        # STAMP THREE — BUILT NEW GROUND: an OBSERVATION.
        # It sees less than the other two (the Broken
        # Rule): new matter in the answer, beyond the
        # material and the words before it, observed —
        # never proved.
        new_terms = sorted(answer_terms - material_terms
                           - before_terms)
        stamp_three = {
            "stamped": len(new_terms) >= 3,
            "observation": True,
            "evidence": ("OBSERVATION — the answer "
                         "carries matter beyond the set "
                         "material and the words before "
                         "it (%s); this stamp observes, "
                         "it does not prove: it sees "
                         "less than the other two, per "
                         "the Broken Rule"
                         % ", ".join(new_terms[:4]))
            if len(new_terms) >= 3 else
            "OBSERVATION — no new matter beyond the "
            "material and the words before it is "
            "observed in this answer; this stamp sees "
            "less than the other two, per the Broken "
            "Rule"}
        checklist.append({
            "round": transfer["round"],
            "student": speaker, "held": False,
            "stamps": {
                "answered_the_question": stamp_one,
                "used_the_material": stamp_two,
                "built_new_ground": stamp_three}})
        incoming[hearer] = text
    return checklist


def checklist_lines(checklist):
    """The checklist, printed for the sitting report:
    Stan's stamps, per answer, with their evidence.
    Observations, never scores."""
    lines = ["Stan's observation stamps, per answer — "
             "observations, never scores:"]
    if not checklist:
        lines.append("  no answers stand in the record "
                     "to observe")
        return lines
    for entry in checklist:
        if entry["held"]:
            lines.append("  round %d · %s — %s"
                         % (entry["round"],
                            entry["student"],
                            entry["note"]))
            continue
        stamps = entry["stamps"]
        lines.append("  round %d · %s:"
                     % (entry["round"], entry["student"]))
        for key, label in (
                ("answered_the_question",
                 "ANSWERED THE QUESTION"),
                ("used_the_material", "USED THE MATERIAL"),
                ("built_new_ground",
                 "BUILT NEW GROUND (observation)")):
            stamp = stamps[key]
            lines.append("    [%s] %s — %s"
                         % ("STAMPED" if stamp["stamped"]
                            else "not stamped",
                            label, stamp["evidence"]))
    return lines


# ---------------------------------------------------------------------
# THE SITTING — the runner itself.
# ---------------------------------------------------------------------


def run_sitting(name_a, name_b, course, subject=None,
                rounds=DEFAULT_ROUNDS, intake=None,
                reports_dir=None):
    """Run one sitting of the Benchmark Test: two seated
    students, Stan's assignment, the exchange through the
    Chamber's monitor, Stan refereeing from the record, and
    Ricky's calculation from the honest record. Returns the
    sitting: the report path, the record's path, the counts,
    and the history as it now stands. Refusals come back as
    CompeteRefusal, with the reason stated plainly — the
    runner refuses rather than invent."""
    intake = intake if intake is not None else intake_mod.Intake()
    reports_dir = reports_dir or REPORTS_DIR
    os.makedirs(reports_dir, exist_ok=True)

    entry_a = find_student(intake, name_a)
    entry_b = find_student(intake, name_b)
    if entry_a["name"] == entry_b["name"]:
        raise CompeteRefusal(
            "a sitting takes TWO students: %s cannot compete "
            "against itself — call a second seated student"
            % entry_a["name"])
    for entry in (entry_a, entry_b):
        ready, reason = compete_readiness(entry, intake)
        if not ready:
            raise CompeteRefusal(reason)
    assignment = assignment_for(course, subject)

    rig_a = ReplyRoadRig(entry_a, intake)
    rig_b = ReplyRoadRig(entry_b, intake)
    topic = ("%s — %s" % (assignment["subject"],
                          assignment["course"]))
    # THE BENCH'S KNOCK — both roads must answer before any
    # record is written.
    for rig, other in ((rig_a, rig_b), (rig_b, rig_a)):
        try:
            rig.knock(other.name, topic)
        except ReplyRoadError as exc:
            raise CompeteRefusal(
                "the sitting did not run: %s The bench's "
                "knock went unanswered, so no record was "
                "opened and nothing was counted." % exc)

    stamp = _stamp()
    suffix = 1
    while os.path.exists(os.path.join(
            reports_dir, "sitting-%s.txt" % stamp)):
        suffix += 1
        stamp = "%s-%d" % (_stamp(), suffix)
    transcript_path = os.path.join(
        reports_dir, "sitting-%s.txt" % stamp)
    result = debate_mod.run_debate(
        rig_a, rig_b, topic, rounds, report_path=transcript_path)
    totals = result["strength"]["totals"]
    checklist = referee_checklist(transcript_path,
                                  assignment)

    history = load_history(reports_dir)
    opened = _now()
    sitting_rows = {}
    for entry in (entry_a, entry_b):
        other = entry_b if entry is entry_a else entry_a
        mine = totals[entry["name"]]
        row = {"when": opened,
               "course": assignment["course"],
               "subject": assignment["subject"],
               "opponent": other["name"],
               "rounds": rounds,
               "turns": mine["turns"],
               "words": mine["words"],
               "questions_put": mine["questions_put"],
               "questions_answered": mine["questions_answered"],
               "questions_received": mine["questions_received"],
               "report": os.path.basename(transcript_path)}
        history["students"].setdefault(entry["name"],
                                       []).append(row)
        sitting_rows[entry["name"]] = row
    history_path = save_history(history, reports_dir)

    report_path = os.path.join(
        reports_dir, "sitting-report-%s.txt" % stamp)
    lines = []
    lines.append("=" * 69)
    lines.append(TEST_NAME)
    lines.append("A SITTING — run by %s (compete.py)"
                 % STATION_NAME)
    lines.append("Bench Press 2027 — a Knowledge Learning "
                 "Center. A learning floor, never a harm "
                 "floor, for either side.")
    lines.append("Opened: %s" % opened)
    lines.append("=" * 69)
    lines.append("")
    lines.append("THE STUDENTS — inserted at the Intake, one "
                 "seat each:")
    for entry in (entry_a, entry_b):
        lines.append(
            "  %s — %s, kind %s, version %s · Kindergarten's "
            "floor: %s"
            % (entry["name"], entry["seat"], entry["kind"],
               entry["version"] or "UNSTATED",
               ("%d words issued" % entry["starting_dictionary"]
                ["words"]) if entry.get("starting_dictionary")
               else "UNSTATED"))
    lines.append("")
    lines.append("STAN'S ASSIGNMENT — the teacher hands out "
                 "the work:")
    lines.append("  course: %s (%s)"
                 % (assignment["course"],
                    assignment["course_note"]))
    lines.append("  subject: %s" % assignment["subject"])
    material = assignment["material"]
    lines.append("  shelf material: MIT %s — %s"
                 % (material["number"], material["title"]))
    lines.append("  the material's folder %s on this machine; "
                 "its source: %s"
                 % ("STANDS" if material[
                     "stands_on_this_machine"] else
                    "does not stand (the shelf packages stand "
                    "beside the bench)", material["source"]))
    lines.append("")
    lines.append("THE EXCHANGE — %d rounds across the desk, "
                 "every word through %s under %s:"
                 % (rounds, debate_mod.MONITOR_NAME,
                    debate_mod.SCANNER_NAME))
    lines.append("  the debate record (the transcript the "
                 "monitor wrote): %s" % transcript_path)
    lines.append("  the strength record: %s"
                 % result["strength_path"])
    lines.append("  the record stands at %d of %d bytes%s"
                 % (result["record_bytes"],
                    debate_mod.RECORD_CAP_BYTES,
                    " — THE CAP WAS REACHED and recording "
                    "stopped there, as the record states"
                    if result["record_capped"] else ""))
    lines.append("  the bench's knock: both reply roads "
                 "answered before the sitting; the knock is "
                 "no part of the debate and stands in no count")
    lines.append("")
    lines.append("THE REFEREE'S VIEW — %s:" % REFEREE_NAME)
    for line in referee_view(result["annotations"]):
        lines.append("  " + line)
    lines.append("")
    lines.append("THE REFEREE'S CHECKLIST — %s: three "
                 "observation stamps per answer, read "
                 "from the record. Observations, never "
                 "scores:" % REFEREE_NAME)
    for line in checklist_lines(checklist):
        lines.append("  " + line)
    lines.append("")
    lines.append("RICKY'S CALCULATION — %s: the aptitude "
                 "counts from the honest record. Measurements, "
                 "never verdicts on worth:" % MEASURER_NAME)
    for entry in (entry_a, entry_b):
        lines.append("  %s — %s"
                     % (entry["name"],
                        _counts_line(totals[entry["name"]])))
    lines.append("")
    lines.append("AGAINST EACH STUDENT'S OWN EARLIER SITTINGS "
                 "— improvement measured against self:")
    for entry in (entry_a, entry_b):
        rows = history["students"][entry["name"]]
        lines.append("  %s — %d sitting(s) on the record:"
                     % (entry["name"], len(rows)))
        for number, row in enumerate(rows, 1):
            marker = "  <- this sitting" \
                if row is sitting_rows[entry["name"]] else ""
            lines.append(
                "    %d. %s · vs %s · %s — turns %d · words %d "
                "· questions answered %d of %d put to it%s"
                % (number, row["when"], row["opponent"],
                   row["course"], row["turns"], row["words"],
                   row["questions_answered"],
                   row["questions_received"], marker))
    lines.append("")
    lines.append("THE KEEPING — what each student learned is "
                 "kept: this report, the debate record above, "
                 "and each student's counts in the bench's "
                 "compete history (%s), carried into the next "
                 "sitting. Each student's own learning record "
                 "stands in their seat, and the homework below "
                 "is written toward it." % history_path)
    lines.append("")
    lines.append("THE HOMEWORK — the study list each student "
                 "carries away, built from their own record "
                 "by %s (homework.py):"
                 % homework_mod.ROAD_NAME)
    for entry in (entry_a, entry_b):
        _h_lines, _h_summary = homework_mod.build_study_list(
            entry["name"], reports_dir)
        if _h_summary.get("standing") == "NO RECORD":
            lines.append(
                "  %s — no per-question record stands under "
                "their name, so no study list is built from "
                "this sitting, and none is invented. (A "
                "debate sitting's record is the transcript "
                "and the counts; the homework road reads "
                "per-question records.)" % entry["name"])
        else:
            lines.append(
                "  %s — %d study item(s) from their record: "
                "%d missed, %d unanswered, %d ungraded; "
                "the full list is written to their "
                "learning record by the homework road."
                % (entry["name"],
                   len(_h_summary["items"]),
                   _h_summary["missed"],
                   _h_summary["unanswered"],
                   _h_summary["ungraded"]))
    lines.append("")
    lines.append("Closed: %s" % _now())
    lines.append("Calculated and signed by Ricky — Artificial "
                 "Intelligence Benchmark Tester. He argued no "
                 "side, and he seated no winner: the record is "
                 "the result.")
    with open(report_path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")

    last = {
        "when": opened,
        "students": [
            {"name": entry["name"], "seat": entry["seat"],
             "totals": totals[entry["name"]]}
            for entry in (entry_a, entry_b)],
        "assignment": assignment,
        "rounds": rounds,
        "report": report_path,
        "record": transcript_path,
        "checklist": checklist,
        "strength": result["strength_path"],
        "history": {name: rows for name, rows
                    in history["students"].items()},
    }
    last_path = os.path.join(reports_dir, LAST_SITTING_FILENAME)
    with open(last_path, "w", encoding="utf-8") as handle:
        json.dump(last, handle, indent=2)
        handle.write("\n")

    return {"report": report_path, "record": transcript_path,
            "strength_path": result["strength_path"],
            "last_path": last_path, "history_path": history_path,
            "assignment": assignment, "totals": totals,
            "checklist": checklist,
            "annotations": result["annotations"],
            "history": history}


# ---------------------------------------------------------------------
# THE PANEL'S FACE — the floor's standing state for the panel:
# the seated students and their readiness, the courses and
# their shelf, and the last sitting when one stands.
# ---------------------------------------------------------------------


def panel_summary(intake=None, reports_dir=None):
    intake = intake if intake is not None else intake_mod.Intake()
    reports_dir = reports_dir or REPORTS_DIR
    students = []
    for entry in intake.entries():
        ready, reason = compete_readiness(entry, intake)
        _decl, command, _timeout = reply_declaration(entry,
                                                     intake)
        students.append({
            "name": entry["name"],
            "seat": entry["seat"],
            "kind": entry["kind"],
            "state": entry["state"],
            "reply_road": " ".join(command) if command else None,
            "can_compete": ready,
            "missing": reason,
        })
    courses = []
    for course in COURSES:
        courses.append({
            "name": course["name"],
            "note": course["note"],
            "shelf": [{"number": item["number"],
                       "title": item["title"],
                       "stands": shelf_stands(item)}
                      for item in course["shelf"]],
        })
    last = None
    last_path = os.path.join(reports_dir, LAST_SITTING_FILENAME)
    if os.path.isfile(last_path):
        try:
            with open(last_path, encoding="utf-8") as handle:
                last = json.load(handle)
        except ValueError:
            last = None
    history = load_history(reports_dir)
    if last is None:
        standing = ("No sitting has run yet. Insert two AI "
                    "programs at the Intake — each takes its "
                    "own seat, with Kindergarten's floor — "
                    "pick a course, and press RUN THE SITTING. "
                    "A student competes only through a reply "
                    "road its own seat papers declare; where "
                    "none is declared, the bench says so "
                    "plainly and invents no replies.")
    else:
        standing = ("Last sitting: %s — %s vs %s, on Stan's "
                    "assignment (%s: %s). Its report stands "
                    "at %s."
                    % (last["when"],
                       last["students"][0]["name"],
                       last["students"][1]["name"],
                       last["assignment"]["course"],
                       last["assignment"]["subject"],
                       os.path.basename(last["report"])))
    return {
        "station": STATION_NAME,
        "test": TEST_NAME,
        "order": ("the Captain, Dec 23, 2026: \"I want to be "
                  "able to insert AIs to compete.\""),
        "students": students,
        "courses": courses,
        "last_sitting": last,
        "history": history["students"],
        "spread": counts_spread(history),
        "spread_law": SPREAD_LAW,
        "standing": standing,
        "note": ("Stan assigns the work from the library "
                 "shelf and referees from the record; Ricky "
                 "calculates the aptitude counts from the "
                 "honest record — measurements, never "
                 "verdicts on worth, each student against "
                 "its own earlier sittings."),
    }


def compete_lines(intake=None, reports_dir=None):
    """The floor's standing state, printed plain."""
    summary = panel_summary(intake, reports_dir)
    lines = [STATION_NAME, summary["test"],
             "the Captain's order: %s" % summary["order"], ""]
    lines.append("SEATED STUDENTS:")
    if not summary["students"]:
        lines.append("  none — the registry stands empty")
    for student in summary["students"]:
        if student["can_compete"]:
            state = ("READY — reply road declared: %s"
                     % student["reply_road"])
        else:
            state = "CANNOT COMPETE YET — %s" % student["missing"]
        lines.append("  %s — %s (%s): %s"
                     % (student["name"],
                        student["seat"] or "no seat",
                        student["kind"], state))
    lines.append("")
    lines.append("THE COURSES, AND STAN'S SHELF:")
    for course in summary["courses"]:
        shelf = "; ".join(
            "MIT %s — %s (%s)"
            % (item["number"], item["title"],
               "stands" if item["stands"] else "not on this "
               "machine") for item in course["shelf"])
        lines.append("  %s — %s" % (course["name"], shelf))
    lines.append("")
    lines.append(summary["standing"])
    return lines


def main(argv):
    if "--run" in argv:
        idx = argv.index("--run")
        try:
            name_a, name_b = argv[idx + 1], argv[idx + 2]
        except IndexError:
            print("usage: compete.py --run <seat-or-name> "
                  "<seat-or-name> [--course COURSE] "
                  "[--subject SUBJECT] [--rounds N]")
            return 2
        course = "Educational"
        subject = None
        rounds = DEFAULT_ROUNDS
        if "--course" in argv:
            course = argv[argv.index("--course") + 1]
        if "--subject" in argv:
            subject = argv[argv.index("--subject") + 1]
        if "--rounds" in argv:
            rounds = int(argv[argv.index("--rounds") + 1])
        try:
            sitting = run_sitting(name_a, name_b, course,
                                  subject=subject, rounds=rounds)
        except CompeteRefusal as refusal:
            print("THE SITTING IS REFUSED — %s" % refusal)
            return 2
        print("THE SITTING RAN.")
        print("  report: %s" % sitting["report"])
        print("  record: %s" % sitting["record"])
        for name, totals in sitting["totals"].items():
            print("  %s — %s" % (name, _counts_line(totals)))
        return 0
    print("\n".join(compete_lines()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
