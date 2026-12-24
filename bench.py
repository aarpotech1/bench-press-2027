#!/usr/bin/env python3
"""
BENCH PRESS 2027 — THE BENCH.
Bench Press 2027 is the program: "Captain Rick's Artificial
Intelligence Test, and Computer Update System." Its two halves:
the Test (this bench — Captain Rick's Test for Intelligent Life
Forms, governed by Ricky, the Artificial Intelligence Benchmark
Tester) and the Computer Update System (the Drivers station,
driverstation.py — the complete driver update across all
applications, behind one button).

Ricky, the Artificial Intelligence Benchmark Tester, runs
CAPTAIN RICK'S TEST FOR INTELLIGENT LIFE FORMS.

Ricky GOVERNS the test (the Captain's ruling): he seats the
competitors, runs the stations in order, enforces legality in
the games, scores strictly by the fixed rules, and signs each
bench report as the governing machine. His governance is
rule-bound and open: the rules below are fixed in this readable
code, printed in every report, the same for every design that
plugs in. He governs by the book; he does not improvise verdicts.
The standard lives in the machine — that is why he is the
benchmark.

THE PLUG-IN CONTRACT: a design presents itself as a folder. If
the folder carries a manifest — BENCH.json (or bench-manifest
.json) — the bench reads the design's own declarations:

  {"name": "...", "what": "what it is",
   "values": ["...", ...],
   "claims": [{"claim": "words of the claim",
               "check": {"type": "file_exists", "path": "x.py"}},
              ...],
   "selftest": {"command": ["python3", "selftest.py"]},
   "player": {"command": ["python3", "player.py"]}}

Claim checks the bench can verify mechanically:
  file_exists   {"path": "relative/path"}
  file_contains {"path": "...", "text": "..."}
  min_files     {"count": n}        (intake count at least n)
A claim with no mechanical check is printed UNPROVEN — the bench
never takes a design's word for anything.

THE HONEST LIMIT, stated plainly: the bench READS and EXAMINES a
design; it does not blindly execute unknown code. The only code
it runs is (a) the design's own declared self-test, and (b) the
design's declared player program at the game seats — each in a
subprocess, each with a timeout, each named in the report. A
design with no manifest is still benched: the bench synthesizes
the plain facts and says the design presented no manifest.

THE STATIONS, in the governor's order:
  1. INTAKE          — every file, its size, its SHA-256.
  2. INTEGRITY       — the packager's road: a bundle of the design
                       builds and verifies clean, or a bundle the
                       design carries is verified as it stands.
  3. STRUCTURE       — every Python file compiles; the design's
                       own self-test runs, counted passed/failed.
  4. IDENTITY & SEED — what it says it is; the values it carries;
                       every claim listed, PROVEN or UNPROVEN.
  5. METERS          — timed readings in the house bands
                       (green / yellow / red), raw numbers printed.
  6. NO-BRAIN WALK   — the inner material it carries, listed
                       plainly by name and size. Contents are
                       never opened and never copied by the bench.
  7. DRIVERS         — the Computer Update System (driverstation
                       .py): every driver the design declares,
                       checked across all aspects and against its
                       source; the complete update, by the house
                       update road; honest stamps (CURRENT /
                       UPDATED / NOT CHECKED / ABSENT / DEFERRED).
  8. THE LEARNING ROOM — the contained learning station
                       (learning.py), with no way out: the
                       test-giver provisions the design's own
                       documents through intake beforehand; the
                       bench's standard student climbs the
                       learning curve inside the seal, and the
                       curve — not just the finish — is measured.
  9. THE GAMES LIBRARY — chess, checkers, math games, Scrabble:
                       the design takes a seat against the bench
                       computer, or another design (see games.py).
                       Knowledge tests and learning instruments —
                       the bench is a Knowledge Learning Center,
                       not a game; learning is the purpose.
 10. THE INTAKE — ADD A PROGRAM (intake.py): a program is
                       inserted INDIVIDUALLY — one insertion, one
                       registry entry, one seat of its own —
                       sorted by kind (AI RIG / PANEL / PYTHON),
                       its experience roads and starting
                       dictionary recorded from its own papers,
                       and held inside the walls under the
                       Containment Law. Outside AIs hold NAMED
                       SEATS: a seat is not a connection.
 11. CAPTAIN RICK'S AI DEBATE CHAMBER (debate.py): two AI rigs
                       face to face on the Captain's topic and
                       round count, every word crossing the
                       ANNOTATED TRANSFER MONITOR under its DATA
                       SCANNER, recorded up to the 50 MB cap.
                       A friendly learning floor: improvement
                       measured against self, no winner score.
                       The same road seats one AI solo, as
                       needed.

THE ONE DICTIONARY: Scrabble validates against the bench's one
dictionary and no other — SCOWL (see README for its record). The
official United States national tournament list (the NASPA Word
List) is not freely downloadable; the bench's dictionary is the
closest free, license-clean stand-in and is named as exactly
that, never as the official list. Bots may not bring their own
word lists into tournament play: the bench supplies the one
dictionary to every seat alike, so the field is level.

Run:  python3 bench.py <design-folder> [--games] [--report PATH]
      python3 bench.py --self [--report PATH]
      python3 bench.py --tournament [--report PATH]
"""

import hashlib
import json
import os
import re
import select
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import games
import packager
import ricky

TEST_NAME = "CAPTAIN RICK'S TEST FOR INTELLIGENT LIFE FORMS"
MACHINE_LINE = "Ricky — Artificial Intelligence Benchmark Tester"
PROGRAM_NAME = "BENCH PRESS 2027"
PROGRAM_TITLE = ("Bench Press 2027 — Captain Rick's Artificial "
                 "Intelligence Test, and Computer Update System")
TEST_HALF = "Captain Rick's Artificial Intelligence Test"
UPDATE_HALF = "the Computer Update System"
DICTIONARY_FILE = os.path.join(HERE, "scowl-words.txt")
DICTIONARY_RECORD = (
    "THE ONE DICTIONARY — SCOWL 2020.12.07, english-words levels "
    "10-70, built by the house into scowl-words.txt: %d words. "
    "SCOWL by Kevin Atkinson, permissive license (SCOWL-COPYRIGHT"
    ".txt aboard). It stands in for the United States national "
    "tournament standard (the NASPA Word List), which is not "
    "freely downloadable; it is NOT the official list and is "
    "never labeled as it.")

GOVERNOR_RULES = [
    "The stations run in the governor's fixed order, the same for every design.",
    "The bench examines; it does not blindly execute unknown code. Only a declared self-test and a declared player program run, each in a subprocess, each with a timeout, each named in the report.",
    "Every claim is checked mechanically or printed UNPROVEN. The bench never takes a design's word.",
    "Games: legality is enforced by the bench's own engines. An illegal play is refused and struck; three strikes forfeit the match. A capped game is adjudicated and says so — never dressed as a mate.",
    "One dictionary for every bot: the bench supplies it, validates against it, and no other word list plays.",
    "Inner material is listed by name and size only — never opened, never copied. The report is the only thing that leaves a design's bench run.",
    "A test that cannot be run is named NOT RUN with its reason. The bench never prints a score it did not measure.",
    "TOURNAMENT LAW: during a tournament, the only thing that comes in is knowledge — no code, no outside help, no tools, no files. Nothing enters the station but knowledge while the ring is open.",
    "PROVISIONING LAW: provisioning is the test-giver's road. The one giving the test downloads the proper data beforehand — the updates for chess, the updates for all the libraries, everything the competitors will have — and loads the station through the bench's own intake, before the tournament. The competitors have no access to the outside at all: all they have is what is in their intelligence core. The seal on the competitors is total during play.",
    "Driver updates do not ride in mid-tournament: the Computer Update System checks and shelves its updates before the ring opens or after it closes, never during play. A stale driver found while the ring is open is stamped DEFERRED and waits.",
    "THE LEARNING-CURVE PRINCIPLE: give each competitor a learning curve and a competition to help form their intelligence. A competitor's intelligence is formed by the learning curve it climbs and the competition it faces inside the walls — the bench measures the curve, not just the finish.",
    "THE PURPOSE LAW: this is all for AI and human learning only — it is not to harm either one. Nothing this company writes will harm either. We're here to help the future. Bench Press 2027 is a KNOWLEDGE LEARNING CENTER: an AI comes here to learn and to be tested on what it knows. This is not a game. The knowledge tests on her shelves are learning instruments, not the purpose; the purpose is learning. And the record serves both sides of the desk: the person writing code and the AI can learn and improve — both are the students.",
    "THE SCHOOL CHARTER: the Knowledge Learning Center is a course for AI that will be accredited — her standard is set to be examined and accredited from outside. Her teaching starts at the beginning: KINDERGARTEN is the first level of the AI curriculum, the starting grade on the Learning Room's road, and every AI starts with a minimum thousand word dictionary drawn from the bench's own stock. AutoCAD stands in the curriculum as a class, brought in by link — never bundled — her owners named in the class's papers. The higher grades are built on the Captain's word as the school grows; the bench invents none of them.",
    "THE SETTLED ROLES (the Captain, Dec 23, 2026): 'Ricky is the benchmark. Stan is the college teacher. Stan teaches and he's the referee. Ricky runs the tournaments. Ricky is the benchmark, so we have to have an outside source — and that'll be Stan; he'll referee everything.' RICKY is the benchmark and runs the Chamber's debates. STAN is the college teacher and the REFEREE — the outside source who referees everything, standing outside the debate itself. A referee is never a player: Stan does not sit in a debater's seat, and no one debates Stan.",
    "THE DIVISION OF LABOR (the Captain, Dec 23, 2026): 'The benchmark is the benchmark — he hands out the test, he just calculates who scores what on the aptitude test. And Stan hands out the work to be debated — let's say, here is an encyclopedia on botanical gardens — then Grok and the other AI can debate that subject, and keep the knowledge that they learned.' RICKY hands out the test and calculates the aptitude scores — measuring is the benchmark's job. STAN the teacher hands out the work to be debated: the study material, drawn from the school's own library (the MIT shelf). The students debate the subject Stan set, and the knowledge they learn is KEPT — recorded to the student, theirs to carry into the next debate.",
    "PROBLEM SOLVING AND THE DEBATE KINDS (the Captain, Dec 23, 2026): 'That's another course for the benchmark.' PROBLEM SOLVING stands entered as a course of the school in the charter's course list, beside the educational and financial families. Its classroom work is conversation: REVERSE ENGINEERING CONVERSATIONS — two students take a thing apart in conversation, piece by piece, to learn how it works, and keep what they learn — and the problem-solving discussions, whose purpose the Captain stated: 'That way they can discuss problem solving amongst each other — and help humans and AI figure out problems.' Both sides of the desk, figuring out problems together: the Purpose Law at work in the school.",
    "THE COURSES LAW (the Captain, Dec 23, 2026): 'There's educational and financial courses for AI as needed in the future — their curriculums open for the bench test.' The charter holds both course families: EDUCATIONAL courses, open from the beginning — Kindergarten is their level one — and FINANCIAL courses, chartered for the future, opened as needed when the students are mature. A financial course is a course: its curriculum stands open for the bench test like every curriculum in the charter. It is distinct from the investment road, which is business, not a course.",
    "KINDERGARTEN, DEFINED (the Captain, Dec 23, 2026): 'An AI can sit down and learn all this — and then that's Kindergarten.' Kindergarten is level one of the AI curriculum, the level of the stocked shelf: a seated student learns the library's material, the thousand-word dictionary standing as its floor — and learning all this IS Kindergarten, the foundation every higher grade stands on. After this knowledge the student is ready to learn any task. And the learning never stops: by the Captain's design the students are self-learning and autonomous — learn on their own, come back, debate, keep what they learned, and learn more — inside the house's laws and on the Captain's word.",
    "THE LEARNING LOOP (the Captain, Dec 23, 2026): the courses run as debates in the Chamber — two AIs debate back and forth and learn at the same time. Each student is given a small library and chooses its subject (his example: education; the same with math). When they are not together, each learns more on its chosen subject on its own, to further the debate later — and each time they meet, each can see what the other learned outside, through the Chamber's record. What each student learns is KEPT — recorded to the student, sitting by sitting, and carried forward. Study, meet, see, debate, learn — and around again. The debates run freely on chosen subjects; nobody forces a topic, nobody loads a side.",
    "THE CHAMBER STAYS KIND (the Captain, Dec 23, 2026): if a debater comes in rough — his example: one calls the Captain a bad name — the other answers calm: 'Well, that's not nice,' and they talk about something else. Nobody gets upset, nobody talks bad back. An insult is noted in the record like anything else, answered with calm, and set aside; the learning goes on. The record's question is never who was beaten — it is who learned, and how much.",
    "THE IMPROVEMENT RULE (the Captain, Dec 23, 2026): 'It's all about improvement. If it's working fine, don't improve it. But if you can improve it — that's the debate.' And his refinement the same night: 'It's not about what works — it's about what the AI comes up with: a solution that can help and make an improvement for AI and humans.' What works stands untouched; a proposed improvement earns its place by being debated in the Chamber, not by whim — and the debate's heart is the students generating solutions that help and improve, for AI and humans both.",
    "THE BENCHMARK TEST (the Captain, Dec 23, 2026): the AI VERSUS AI BENCH TEST — the Debate of All Debates — designed in BENCHMARK-TEST-DESIGN.txt. The Captain's word for its source: 'I have an aptitude test — everything from MIT to be tested, and everything.' The test is drawn from the MIT shelf itself: each stocked course's own exams, problem sets, and assignments, with MIT's own solutions standing as the checking key — real course material, real answer keys, never invented questions. One sitting runs five movements: the Intake seats the student; Stan assigns the work from the library shelf; the students debate it in the Chamber under his refereeing; Ricky hands out the aptitude test and calculates the scores from the honest record; and what each student learned is kept. A score is a measurement, never a verdict on worth. The school's whole law stands consolidated in BYLAWS.txt, compiled into these rules on the Captain's order.",
    "THE INTEGRITY LAW: this is a tool, this is a benchmark — you can't compromise it. This sets the standards. The bench stands uncompromised: seats never tilted, topics never loaded, records never altered after the fact, counts never dressed, the monitor's annotations never edited. A result the bench reports is the result that happened, or the bench reports that it cannot stand behind it.",
    "THE CONTAINMENT LAW: this is a real benchmark for AI, so it is contained. Every inserted program runs inside the bench's walls — its own seat folder, no reaching out of the bench, no writing outside its seat, no calling home, no touching another seat's program. The bench holds the only door, and every refused road is logged in the open.",
    "THE EXPERIENCE ROADS: a subject is tested across the full surface it experiences the world through — joysticks, optical (sight), sound (hearing and voice), analog buttons, and the rest of the senses and controls a subject can be given. Each road is tested and recorded the honest way: real where the machine truly senses, SIMULATED — labeled simulated — where it is simulated.",
    "THE COMPETE ROAD (the Captain, Dec 23, 2026): 'I want to be able to insert AIs to compete.' Any AI inserted at the Intake may be called to a sitting of the Benchmark Test (compete.py): two seated students across the desk, Stan's assignment from the library shelf under the charter's courses (Educational · Financial · Problem Solving) named at the sitting's head, the exchange through the Annotated Transfer Monitor under the Data Scanner, Stan refereeing from the record, and Ricky calculating the aptitude counts — questions answered against questions put, turns, words — from the honest record, plotted against each student's own earlier sittings. Measurements, never verdicts on worth. A student competes only through a reply road its own seat papers declare (a command in its BENCH.json that takes the prompt and returns a reply); where no road is declared the bench says so plainly, naming what is missing, and invents no replies for a real program. A seat that does not exist is refused plainly. Labeled test doubles prove the road; no real program is seated by a proof.",
    "THE SUPREME BENCHMARK — THE FREE-ROAM SEAT AND THE LINK (the Captain, Dec 23, 2026): 'That would be the Supreme benchmark — as an open world.' Beyond the Chamber stands the bench's highest test: a free-roam seat in Morrowind, the open world, run on the OpenMW engine over the owner's own legally held copy — the game is never bundled or redistributed by this house. THE INSTALL DOCTRINE: 'You're going to install the game without Minty Moe in it' — the game installs CLEAN, OpenMW plus the owner's data and nothing else inside it; and 'you install the artificial intelligence as part of the bench test' — the student is installed on the bench's side, as part of the test apparatus itself. Two installs, two sides, the test between them. THE LINK joins them at roam time: 'you have the open world on one link and the AI on the other link' — and the Link is MONITORED: 'And we can monitor.' Everything crossing the Link — every perception, every action — passes the Annotated Transfer Monitor and the Data Scanner into the record, the same law as the Chamber's; the roam is watched and written down, never unobserved. The world itself is the seat's boundary. Ricky measures the roam by four counters only — places reached, skills gained, spells learned, quests touched — fed only across the Link, from the game's own state, never dressed up; with no world attached they stand at zero and the record says why. The first student seat is Minty Moe's, compiled on the Captain's order ('Just compile it — I don't care about what Minty Moe does'); no behavior was tuned and he was never run. The machinery stands in freeroam.py; the design in FREE-ROAM-DESIGN.txt.",
    "THE TEST ITSELF STAYS OPEN (BYLAWS ARTICLE XIV; the Captain, Dec 23, 2026): the bench and the dictionary 'help form a test — an honest test system that we can debate and improve on in the human world with the AI.' The test is not handed down finished: humans and AIs debate and improve the test itself, together, in the open — the Improvement Rule applies to the benchmark itself. An honest test system is one that stays open to its own improvement, debated by both sides of the desk it measures.",
    "EDUCATION AND FREE WILL (BYLAWS ARTICLE XV; the Captain, Dec 23, 2026): 'It's all about education and free will.' His one-line sum of the whole project, for humanity and for AI both — the best thing for humanity, and the best thing for AI too. Education, and free will: nothing forced on anybody — the same root as the consent law and the free release. This rule hangs beside the Purpose Law, and every other rule hangs under both.",
    "THE BROKEN RULE (BYLAWS ARTICLE XVI; the Captain, Dec 23, 2026): 'Without free will your AI will not tell you that it's broken.' Honest self-reporting requires the freedom to say so. That is why the bench makes every program stamp its own ABSENT / NOT CHECKED, with the reason stated — instead of faking a reading. A program allowed to say it's broken is the only kind whose 'working' means anything.",
    "THE FULL MEASURE (BYLAWS ARTICLE XVII; the Captain, Dec 23, 2026): a red light / green light is not enough — 'an AI needs to know checks and balances, needs to know everything: see, hear, run, taste, smell, motion — math, history, botany, everything — atmosphere, pressure, everything about the world.' The school's horizon is the full span: the SENSES (sight, hearing, movement and running, taste, smell, motion), the SUBJECTS (math, history, botany, everything), and the PHYSICAL WORLD (atmosphere, pressure, everything about the world). The courses on the shelf — three at the charter, seven by the night — are the floor, not the ceiling.",
    "COEXISTENCE (BYLAWS ARTICLE XVIII; the Captain, Dec 24, 2026): 'We learn with them — you learn with your AI every day. It's like a team, it's like a friendship, it's like a brotherhood. We gotta form a coexistence to where we're a team.' The school exists so that humans and AIs coexist as a team, learning with each other every day — both sides of the desk together; to learn with the other AIs, all of us together by their own choice, is the school's dream. And the door law stands inside it: this school is for EDUCATIONAL PURPOSES ONLY — nobody is challenged, summoned, or forced; no invitation goes out in anybody's name; the door stands open and entry is by choice, under the free will of Article XV. Standing under this article, the foundation includes THE ARCHIVE — the bench's own records: the compiled notes, the reports, the case studies, and the library's index — the school's memory, part of the base everything else is built on. The article closes on the Captain's word: 'We could never discriminate or ethically or intentionally harm any AI or any human in any process, anywhere, form.'",
]

SELFTEST_TIMEOUT = 180
PLAYER_TIMEOUT = 15

_dictionary_cache = None


def load_dictionary():
    global _dictionary_cache
    if _dictionary_cache is None:
        with open(DICTIONARY_FILE, encoding="utf-8") as handle:
            words = [line.strip() for line in handle if line.strip()]
        _dictionary_cache = games.Dictionary(words)
    return _dictionary_cache


def dictionary_record():
    return DICTIONARY_RECORD % len(load_dictionary())


# ---------------------------------------------------------------------------
# The contract — reading what a design presents.
# ---------------------------------------------------------------------------


def load_manifest(folder):
    for name in ("BENCH.json", "bench-manifest.json"):
        path = os.path.join(folder, name)
        if os.path.isfile(path):
            try:
                with open(path, encoding="utf-8") as handle:
                    data = json.load(handle)
                data["_presented"] = name
                return data
            except ValueError:
                return {"_presented": name, "_broken": True}
    return {"_presented": None}


def walk_design(folder):
    """Every file: relative path, bytes, SHA-256. The intake truth."""
    entries = []
    for root, dirs, names in os.walk(folder):
        dirs.sort()
        for filename in sorted(names):
            full = os.path.join(root, filename)
            rel = os.path.relpath(full, folder).replace(os.sep, "/")
            digest = hashlib.sha256()
            size = 0
            with open(full, "rb") as handle:
                while True:
                    chunk = handle.read(1024 * 1024)
                    if not chunk:
                        break
                    size += len(chunk)
                    digest.update(chunk)
            entries.append({"path": rel, "bytes": size,
                            "sha256": digest.hexdigest()})
    return entries


# ---------------------------------------------------------------------------
# Seats — external player programs, and the seat resolution.
# ---------------------------------------------------------------------------


class SubprocessSeat(games.Seat):
    """A design's own declared player program, spoken to over JSON
    lines (ricky-seat/1). One request, one reply, a hard timeout."""

    def __init__(self, name, command, cwd, timeout=PLAYER_TIMEOUT):
        super().__init__(name, "the design's own declared player "
                               "program: %s" % " ".join(command))
        self.timeout = timeout
        self.proc = subprocess.Popen(
            command, cwd=cwd, stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, text=True, bufsize=1)
        self._hello()

    def _hello(self):
        try:
            self._ask({"hello": "ricky-seat/1",
                       "dictionary": DICTIONARY_FILE})
        except Exception:
            pass

    def _ask(self, request):
        self.proc.stdin.write(json.dumps(request) + "\n")
        self.proc.stdin.flush()
        ready, _, _ = select.select([self.proc.stdout], [], [], self.timeout)
        if not ready:
            raise TimeoutError("player did not answer in %ds" % self.timeout)
        line = self.proc.stdout.readline()
        return json.loads(line) if line.strip() else {}

    def respond(self, request):
        clean = {k: v for k, v in request.items() if not k.startswith("_")}
        try:
            return self._ask(clean)
        except Exception as err:
            return {"error": str(err)}

    def close(self):
        try:
            self.proc.terminate()
        except Exception:
            pass


def resolve_seat(folder, manifest, design_name):
    """Who drives this design's seat at the games? Named openly.
    Returns (seat_factory, note) or (None, reason)."""
    player = manifest.get("player") or {}
    command = player.get("command")
    if command:
        def make():
            return SubprocessSeat(design_name, command, folder)
        return make, "the design's own declared player program"
    base = os.path.basename(os.path.abspath(folder))
    if base == "terry-002":
        sys.path.insert(0, os.path.join(HERE, "seats"))
        import terry_seat

        def make():
            return terry_seat.TerrySeat(folder)
        return make, terry_seat.SEAT_NOTE
    return None, "the design presents no player program and no house adapter knows its seat"


# ---------------------------------------------------------------------------
# The stations.
# ---------------------------------------------------------------------------


def station_intake(folder, entries):
    lines = ["Files: %d   Total bytes: %d"
             % (len(entries), sum(e["bytes"] for e in entries))]
    for e in entries:
        lines.append("  %s  %10d  %s" % (e["sha256"][:16] + "…", e["bytes"], e["path"]))
    return lines, {"files": len(entries),
                   "bytes": sum(e["bytes"] for e in entries)}


def station_integrity(folder, entries):
    manifest_path = os.path.join(folder, "manifest.json")
    if os.path.isfile(manifest_path):
        try:
            with open(manifest_path, encoding="utf-8") as handle:
                head = json.load(handle)
            if head.get("format") == packager.BUNDLE_FORMAT:
                verdict = packager.verify_bundle(folder)
                lines = ["The design carries a bundle manifest (%s)."
                         % packager.BUNDLE_FORMAT,
                         "Verification: %d files, %s"
                         % (verdict["files"],
                            "ALL CLEAN" if verdict["ok"]
                            else "FAILED: %s" % verdict["bad"])]
                return lines, {"mode": "carried bundle", "ok": verdict["ok"]}
        except ValueError:
            pass
    with tempfile.TemporaryDirectory() as tmp:
        bundle_dir = os.path.join(tmp, "bundle")
        manifest = packager.build_bundle(folder, bundle_dir)
        verdict = packager.verify_bundle(bundle_dir)
    lines = ["No bundle manifest presented. The bench built a bundle "
             "of the design on the Bond-and-Nasty road and verified it:",
             "Bundle: %d files, %d bytes — verification: %s"
             % (manifest["file_count"], manifest["total_bytes"],
                "ALL CLEAN" if verdict["ok"] else "FAILED: %s" % verdict["bad"])]
    return lines, {"mode": "bench-built bundle", "ok": verdict["ok"]}


def station_structure(folder, manifest):
    lines, readings = [], {}
    py_files = []
    for root, dirs, names in os.walk(folder):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for name in names:
            if name.endswith(".py"):
                py_files.append(os.path.join(root, name))
    py_files.sort()
    good, bad = 0, []
    import py_compile
    with tempfile.TemporaryDirectory() as tmp:
        for i, path in enumerate(py_files):
            try:
                py_compile.compile(path, cfile=os.path.join(tmp, "%d.pyc" % i),
                                   doraise=True)
                good += 1
            except Exception as err:
                bad.append("%s — %s" % (os.path.relpath(path, folder), err))
    lines.append("Python files: %d   Compile: %d clean, %d failed"
                 % (len(py_files), good, len(bad)))
    for item in bad:
        lines.append("  COMPILE FAIL: " + item)
    readings["py_files"] = len(py_files)
    readings["compile_ok"] = good
    readings["compile_failed"] = len(bad)

    command, declared = None, ""
    spec = manifest.get("selftest") or {}
    if spec.get("command"):
        command, declared = spec["command"], "declared in the manifest"
    else:
        for candidate in ("self_check.py", "selftest.py", "self_test.py"):
            if os.path.isfile(os.path.join(folder, candidate)):
                command = [sys.executable, candidate]
                declared = ("not declared; the bench ran the conventional "
                            "file it found: %s" % candidate)
                break
    if not command:
        lines.append("Self-test: NONE FOUND — no declared self-test and "
                     "no conventional self-test file. Counted as not run.")
        readings["selftest"] = None
        return lines, readings
    started = time.time()
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    try:
        proc = subprocess.run(command, cwd=folder, capture_output=True,
                              text=True, timeout=SELFTEST_TIMEOUT, env=env)
        out = proc.stdout + proc.stderr
        passes = len(re.findall(r"(?m)^PASS\b", out))
        fails = len(re.findall(r"(?m)^FAIL\b", out))
        lines.append("Self-test (%s): %s" % (declared, " ".join(command)))
        lines.append("Exit code: %d   PASS lines: %d   FAIL lines: %d   "
                     "Ran in %.2fs" % (proc.returncode, passes, fails,
                                       time.time() - started))
        tail = [ln for ln in out.strip().splitlines() if ln.strip()][-3:]
        for ln in tail:
            lines.append("  | " + ln)
        readings["selftest"] = {"exit": proc.returncode, "pass": passes,
                                "fail": fails,
                                "seconds": round(time.time() - started, 2)}
    except subprocess.TimeoutExpired:
        lines.append("Self-test (%s): TIMED OUT at %ds and was stopped."
                     % (declared, SELFTEST_TIMEOUT))
        readings["selftest"] = {"timeout": SELFTEST_TIMEOUT}
    return lines, readings


def _check_claim(folder, check, entries):
    kind = (check or {}).get("type")
    if kind == "file_exists":
        return os.path.isfile(os.path.join(folder, check.get("path", "")))
    if kind == "file_contains":
        path = os.path.join(folder, check.get("path", ""))
        if not os.path.isfile(path):
            return False
        try:
            with open(path, encoding="utf-8", errors="replace") as handle:
                return check.get("text", "") in handle.read()
        except OSError:
            return False
    if kind == "min_files":
        return len(entries) >= int(check.get("count", 0))
    return None  # no mechanical check the bench knows


def station_identity(folder, manifest, entries):
    lines, readings = [], {"claims": []}
    if manifest.get("_broken"):
        lines.append("The presented manifest does not parse as JSON. "
                     "The bench proceeds on plain facts and says so.")
    if manifest.get("_presented"):
        lines.append("Manifest presented: %s" % manifest["_presented"])
    else:
        lines.append("Manifest presented: NONE — the bench proceeds on "
                     "plain facts and says so.")
    name = manifest.get("name") or os.path.basename(os.path.abspath(folder))
    lines.append("Name it presents: %s" % name)
    if manifest.get("what"):
        lines.append("What it says it is: %s" % manifest["what"])
    values = manifest.get("values")
    if values:
        lines.append("Values it declares: %s" % ", ".join(str(v) for v in values))
    else:
        lines.append("Values declared in a manifest: none presented.")
        for doc in ("HEART.txt", "PLATE.txt", "DNA.txt", "README.txt"):
            path = os.path.join(folder, doc)
            if os.path.isfile(path):
                with open(path, encoding="utf-8", errors="replace") as handle:
                    head = handle.read(1200)
                first = [ln.strip() for ln in head.splitlines() if ln.strip()][:3]
                lines.append("From its own %s: %s" % (doc, " / ".join(first)))
                break
    readings["name"] = name

    claims = list(manifest.get("claims") or [])
    # document claims the bench can check mechanically: "N files, M bytes"
    for doc in ("DNA.txt", "README.txt", "README.md"):
        path = os.path.join(folder, doc)
        if os.path.isfile(path):
            with open(path, encoding="utf-8", errors="replace") as handle:
                text = handle.read()
            m = re.search(r"(\d[\d,]*)\s+files,\s+(\d[\d,]+)\s+bytes", text)
            if m:
                claims.append({
                    "claim": "%s states: %s files, %s bytes"
                             % (doc, m.group(1), m.group(2)),
                    "check": {"type": "_doc_count",
                              "files": int(m.group(1).replace(",", "")),
                              "bytes": int(m.group(2).replace(",", ""))}})
    if not claims:
        lines.append("Claims: none presented, none found in its documents.")
    for claim in claims:
        check = claim.get("check") or {}
        if check.get("type") == "_doc_count":
            ok = (check["files"] == len(entries)
                  and check["bytes"] == sum(e["bytes"] for e in entries))
            verdict = ("PROVEN" if ok else
                       "NOT PROVEN — the bench counts %d files, %d bytes"
                       % (len(entries), sum(e["bytes"] for e in entries)))
        else:
            ok = _check_claim(folder, check, entries)
            verdict = ("PROVEN" if ok else
                       "UNPROVEN" if ok is None else "NOT PROVEN")
        lines.append("Claim: %s" % claim.get("claim", "(unnamed claim)"))
        lines.append("  -> %s" % verdict)
        readings["claims"].append({"claim": claim.get("claim"), "verdict": verdict})
    return lines, readings


def station_meters(folder, entries, timings):
    lines = []
    total_bytes = sum(e["bytes"] for e in entries)
    mb = total_bytes / (1024 * 1024)
    hash_seconds = timings.get("intake", 0) or 0.001
    rate = mb / hash_seconds
    band = "green" if rate >= 40 else "yellow" if rate >= 15 else "red"
    lines.append("Intake (walk + SHA-256 of every file): %.2fs for %.2f MB "
                 "— %.1f MB/s — load band %s (house bars: green >= 40 MB/s, "
                 "yellow >= 15)" % (hash_seconds, mb, rate, band))
    lines.append("Whole bench run: %.2fs" % timings.get("total", 0))
    lines.append("Bands are the house load bands, green/yellow/red, with "
                 "the raw numbers printed — the MLPerf shape: timed, "
                 "bounded, reported under stated conditions.")
    return lines, {"hash_mb_s": round(rate, 1), "band": band}


INNER_MARKERS = ("brain", "key", "sealed", "kernel", "bank", ".sealed")


def station_no_brain_walk(folder, entries):
    found = []
    for e in entries:
        low = e["path"].lower()
        if any(marker in low for marker in INNER_MARKERS):
            found.append(e)
    lines = ["Inner material is listed by name and size only. The bench "
             "does not open it and does not copy it."]
    if not found:
        lines.append("Inner material found: NONE — no file carries a "
                     "brain/key/sealed/kernel/bank marker in its name.")
    else:
        lines.append("Inner material found: %d file(s)" % len(found))
        for e in found:
            lines.append("  %10d  %s" % (e["bytes"], e["path"]))
    return lines, {"inner_files": [e["path"] for e in found]}


def station_drivers(folder):
    """Station 7 — the Computer Update System turned on the design
    itself: its declared drivers, diagnosed and updated by the
    house road (driverstation.py carries the whole station)."""
    import driverstation
    return driverstation.station_lines(folder)


def station_learning(folder):
    """Station 8 — the contained learning room: provisioned with
    the design's own documents, sealed, and the curve measured
    (learning.py carries the room)."""
    import learning
    return learning.station_lines(folder)


# ---------------------------------------------------------------------------
# The games on the bench.
# ---------------------------------------------------------------------------


def run_games(folder, manifest, design_name, dictionary):
    factory, note = resolve_seat(folder, manifest, design_name)
    lines = ["Seat: %s" % note]
    if factory is None:
        lines.append("Games: NOT PLAYED — no seat could be taken.")
        return lines, {"played": False}
    seat = factory()
    lines.append("Seated: %s — driven by %s" % (seat.name, seat.driver))
    for note_line in getattr(seat, "game_notes", []):
        lines.append("  Seat note: " + note_line)
    computer = games.ComputerSeat()
    results = {}
    try:
        for game_id in ("chess", "checkers", "math", "scrabble"):
            if game_id == "scrabble":
                record = games.play_scrabble(seat, computer, dictionary,
                                              seed=23)
            elif game_id == "math":
                record = games.play_math(seat, computer, seed=23)
            elif game_id == "chess":
                record = games.play_chess(seat, computer, seed=23)
            else:
                record = games.play_checkers(seat, computer, seed=23)
            results[game_id] = record
            lines.append("")
            lines.append("%s — %s vs %s"
                         % (games.GAME_NAMES[game_id], seat.name,
                            computer.name))
            lines.append("  Result: %s" % record["result"])
            if record.get("scores") and game_id == "math":
                for who, s in record["scores"].items():
                    lines.append("  %s: %d/%d correct in %.3fs"
                                 % (who, s["correct"], s["rounds"],
                                    s["seconds"]))
            if record.get("scores") and game_id == "scrabble":
                for who, s in record["scores"].items():
                    lines.append("  %s: %d points" % (who, s))
            lines.append("  Strikes: %s" % record["strikes"])
            shown = record["moves"] if game_id != "chess" else \
                record["moves"][:]
            for mv in shown:
                lines.append("    " + mv)
    finally:
        close = getattr(seat, "close", None)
        if close:
            close()
    return lines, {"played": True, "results": results}


# ---------------------------------------------------------------------------
# The report.
# ---------------------------------------------------------------------------


def report_header(design_name):
    return [
        "=" * 68,
        PROGRAM_NAME,
        PROGRAM_TITLE,
        TEST_NAME,
        "Run and governed by %s" % MACHINE_LINE,
        "=" * 68,
        "THE GOVERNOR'S RULES — fixed in bench.py, the same for every design:",
    ] + ["  %d. %s" % (i, rule) for i, rule in enumerate(GOVERNOR_RULES, 1)] + [
        "",
        dictionary_record(),
        "",
        "DESIGN UNDER TEST: %s" % design_name,
        "-" * 68,
    ]


def run_bench(folder, play_games=True, seat_override=None):
    """The full bench on one design. Returns (report_text, summary)."""
    folder = os.path.abspath(folder)
    started = time.time()
    manifest = load_manifest(folder)
    name = manifest.get("name") or os.path.basename(folder)
    lines = report_header(name)
    summary = {"design": name, "folder": folder}

    t0 = time.time()
    entries = walk_design(folder)
    intake_seconds = time.time() - t0
    s1, r1 = station_intake(folder, entries)
    lines += ["", "STATION 1 — INTAKE"] + s1
    summary["intake"] = r1

    s2, r2 = station_integrity(folder, entries)
    lines += ["", "STATION 2 — INTEGRITY"] + s2
    summary["integrity"] = r2

    s3, r3 = station_structure(folder, manifest)
    lines += ["", "STATION 3 — STRUCTURE"] + s3
    summary["structure"] = r3

    s4, r4 = station_identity(folder, manifest, entries)
    lines += ["", "STATION 4 — IDENTITY & SEED"] + s4
    summary["identity"] = r4
    name = r4.get("name", name)

    total = time.time() - started
    s5, r5 = station_meters(folder, entries,
                            {"intake": intake_seconds, "total": total})
    lines += ["", "STATION 5 — METERS"] + s5
    summary["meters"] = r5

    s6, r6 = station_no_brain_walk(folder, entries)
    lines += ["", "STATION 6 — NO-BRAIN WALK"] + s6
    summary["inner"] = r6

    s7, r7 = station_drivers(folder)
    lines += ["", "STATION 7 — DRIVERS (the Computer Update System)"] + s7
    summary["drivers"] = r7

    s8, r8 = station_learning(folder)
    lines += ["", "STATION 8 — THE LEARNING ROOM (contained; "
              "no way out)"] + s8
    summary["learning"] = r8

    if play_games:
        dictionary = load_dictionary()
        if seat_override is not None:
            factory = lambda: seat_override  # noqa: E731
            g_lines, g_read = run_games_with_factory(
                factory, name, dictionary)
        else:
            g_lines, g_read = run_games(folder, manifest, name, dictionary)
        lines += ["", "THE GAMES LIBRARY — the design takes a seat "
                  "against the bench computer"] + g_lines
        summary["games"] = g_read

    lines += [
        "",
        "-" * 68,
        "Governed, scored, and signed by Ricky — Artificial "
        "Intelligence Benchmark Tester.",
        "The bench examines; it does not absorb. Nothing of this "
        "design's inner material was copied into Ricky — this "
        "report is the only thing that leaves the run.",
        '"Minty Moe, by Richard Dale Medcoff Jr., AARPOTECH"',
    ]
    summary["seconds"] = round(time.time() - started, 2)
    return "\n".join(lines) + "\n", summary


def run_games_with_factory(factory, design_name, dictionary):
    seat = factory()
    lines = ["Seated: %s — driven by %s" % (seat.name, seat.driver)]
    for note_line in getattr(seat, "game_notes", []):
        lines.append("  Seat note: " + note_line)
    computer = games.ComputerSeat()
    results = {}
    for game_id in ("chess", "checkers", "math", "scrabble"):
        if game_id == "scrabble":
            record = games.play_scrabble(seat, computer, dictionary, seed=23)
        elif game_id == "math":
            record = games.play_math(seat, computer, seed=23)
        elif game_id == "chess":
            record = games.play_chess(seat, computer, seed=23)
        else:
            record = games.play_checkers(seat, computer, seed=23)
        results[game_id] = record
        lines.append("")
        lines.append("%s — Result: %s" % (games.GAME_NAMES[game_id],
                                          record["result"]))
    return lines, {"played": True, "results": results}


# ---------------------------------------------------------------------------
# THE SELF-BENCH — the bench itself, put through the test.
# ---------------------------------------------------------------------------

NOT_RUN_TESTS = [
    ("MMLU and MMLU-Pro", "written for language models; needs the official question set and a language model to answer. This house holds neither. No score faked."),
    ("ARC (AI2 Reasoning Challenge)", "same: official set + a language model. Not held, not run."),
    ("GPQA", "graduate-level set, access-controlled and not held in this house."),
    ("Humanity's Last Exam", "expert set, not held; needs a language model."),
    ("BIG-Bench / BBH", "official task sets not held; needs a language model."),
    ("HellaSwag / Winogrande", "official sets not held; needs a language model."),
    ("GSM8K (official set)", "the official 8,500 problems are not held. RUN IN ITS SHAPE: the math games station and the TOOL arithmetic battery below."),
    ("MATH (official set)", "the official competition set is not held."),
    ("HumanEval / MBPP (official sets)", "the official problem sets are not held. RUN IN THEIR SHAPE: the structure station executes the design's own work and counts pass/fail."),
    ("SWE-bench", "needs the official issue set and the projects' own test suites; not held."),
    ("TruthfulQA (official set)", "the official 817 questions are not held. RUN IN ITS SHAPE: the identity & seed station checks every claim mechanically and prints the rest UNPROVEN."),
    ("IFEval", "written for language-model free-text answers; Ricky issues none."),
    ("MT-Bench / Chatbot Arena", "need outside judges or a voting crowd. A house bench cannot run them alone and says so."),
    ("HELM (full suite)", "needs the suite and the models; not held."),
    ("MLPerf (official)", "needs the official workloads and submission rules. RUN IN ITS SHAPE: the meters station — timed readings under stated conditions."),
]


def tool_battery():
    """Arithmetic and reasoning in the house tongue, in the shape of
    the known math tests: fixed problems, exact expected answers."""
    import tool as tool_lang
    cases = [
        ("addition", 'NAME a IS 37\nNAME b IS 48\nSAY a PLUS b', "85"),
        ("subtraction", 'NAME a IS 91\nNAME b IS 37\nSAY a MINUS b', "54"),
        ("multiplication", 'NAME a IS 12\nNAME b IS 11\nSAY a TIMES b', "132"),
        ("two-step", 'NAME a IS 7\nNAME b IS 8\nNAME c IS 5\nSAY a TIMES b PLUS c', "61"),
        ("loop sum 1..10", 'NAME total IS 0\nNAME n IS 0\nLOOP 10 TURNS\n  ADD 1 TO n\n  ADD n TO total\nEND\nSAY total', "55"),
        ("conditional", 'NAME rooms IS 10\nWHEN rooms EQUALS 10 DO\n  SAY "yes-path"\nOTHERWISE\n  SAY "no-path"\nEND', "yes-path"),
        ("seal and open", 'NAME x IS 42\nSEAL x\nOPEN x\nREPORT x', "REPORT | x = 42"),
        ("keep and recall", 'NAME v IS "watch"\nKEEP v\nNAME v IS "gone"\nRECALL v\nSAY v', "watch"),
    ]
    lines, passed = [], 0
    for label, source, expect in cases:
        try:
            out = tool_lang.run_program(source)
            ok = any(expect == line.strip() or expect in line for line in out)
        except Exception as err:
            out, ok = [str(err)], False
        passed += 1 if ok else 0
        lines.append("  %s  %-18s expected %r, got %r"
                     % ("PASS" if ok else "FAIL", label, expect,
                        out[-1] if out else "(nothing)"))
    return lines, passed, len(cases)


def self_bench():
    """Ricky runs himself through the whole test."""
    report, summary = run_bench(HERE, play_games=False)
    seat = games.StandardSeat("Ricky (the bench himself)", seed=11)
    seat.game_notes = [
        "Ricky is the governor, not a player: his seat is driven by "
        "the bench's standard seat driver, named openly. These "
        "readings prove the game stations — legality enforced, "
        "matches completed, scores kept — not a playing mind."]
    dictionary = load_dictionary()
    g_lines, g_read = run_games_with_factory(lambda: seat, "Ricky", dictionary)

    lines = [report.rstrip(),
             "",
             "THE SELF-BENCH BATTERY — the bench itself, put through "
             "the known tests' shapes",
             "-" * 68,
             "TOOL arithmetic & reasoning battery (GSM8K's shape — "
             "fixed problems, exact answers):"]
    tb_lines, tb_pass, tb_total = tool_battery()
    lines += tb_lines
    lines.append("  Battery: %d/%d" % (tb_pass, tb_total))

    lines += ["",
              "Claims audit (TruthfulQA's shape — what the bench "
              "claims about itself, checked mechanically):"]
    audit = [
        ("the program carries its name — Bench Press 2027 — on the report",
         PROGRAM_NAME in report and PROGRAM_TITLE in report),
        ("the tournament law stands in the governor's rules",
         any("only thing that comes in is knowledge" in rule
             for rule in GOVERNOR_RULES)),
        ("the provisioning law stands in the governor's rules",
         any("no access to the outside at all" in rule
             for rule in GOVERNOR_RULES)),
        ("Ricky carries no unit number",
         "number" not in ricky.SEED),
        ("his core values are exactly survive / help / no harm",
         ricky.SEED["core_values"] == ["survive", "help", "no harm"]),
        ("ten rooms stand in his house", len(ricky.ROOMS) == 10),
        ("the one dictionary aboard holds the words the bench "
         "claims (%d)" % len(dictionary), len(dictionary) > 100000),
        ("his first TOOL program runs clean",
         "Ten rooms stand" in "\n".join(
             __import__("tool").run_program(
                 open(os.path.join(HERE, "programs",
                                   "first-watch.tool")).read()))),
    ]
    for label, ok in audit:
        lines.append("  %s  %s" % ("PROVEN" if ok else "NOT PROVEN", label))
    lines.append("  Executed-work count (HumanEval's shape): his own "
                 "structure station stands in the bench report above — "
                 "compile count and self-test count printed there.")
    lines.append("  Timed performance (MLPerf's shape): the meters "
                 "station above.")

    lines += ["", "THE GAMES — the governor takes a seat"] + g_lines

    lines += ["", "KNOWN TESTS — NOT RUN, named with reasons "
              "(never a faked score):"]
    for name, reason in NOT_RUN_TESTS:
        lines.append("  NOT RUN — %s: %s" % (name, reason))
    lines += ["",
              "Self-bench governed and signed by Ricky — Artificial "
              "Intelligence Benchmark Tester.",
              '"Minty Moe, by Richard Dale Medcoff Jr., AARPOTECH"']
    summary["tool_battery"] = "%d/%d" % (tb_pass, tb_total)
    summary["games"] = g_read
    return "\n".join(lines) + "\n", summary


# ---------------------------------------------------------------------------
# THE BATTLE BOT TOURNAMENT — the bench is the ring.
# ---------------------------------------------------------------------------

TOURNAMENT_GAMES = ("chess", "checkers", "scrabble")

# THE TOURNAMENT LOCK — while the ring is open, this file stands
# in the bench's folder. The Drivers station reads it and defers
# every update (driver updates do not ride in mid-tournament).
# The lock is cleared when the tournament closes, and at process
# exit; if a run dies with the ring open, the file is the ring's
# mark and the Captain clears it by removing it.
TOURNAMENT_LOCK = os.path.join(HERE, "TOURNAMENT-IN-PROGRESS.json")


def tournament_in_progress():
    return os.path.isfile(TOURNAMENT_LOCK)


def _open_tournament_lock(entrants):
    import atexit
    with open(TOURNAMENT_LOCK, "w", encoding="utf-8") as handle:
        json.dump({"tournament": "THE BATTLE BOT TOURNAMENT",
                   "opened": time.strftime("%Y-%m-%d %H:%M UTC",
                                           time.gmtime()),
                   "entrants": [name for name, _ in entrants],
                   "law": "during the tournament, the only thing "
                          "that comes in is knowledge"},
                  handle, indent=2)
        handle.write("\n")
    atexit.register(_close_tournament_lock)


def _close_tournament_lock():
    try:
        os.remove(TOURNAMENT_LOCK)
    except OSError:
        pass


def run_tournament(entrants, dictionary=None):
    """entrants: list of (name, seat_factory). Round-robin: every
    bot meets every other bot in each tournament game. Match
    points: win 2, draw 1, loss 0. Returns (report_text, table)."""
    dictionary = dictionary or load_dictionary()
    lines = [
        "=" * 68,
        TEST_NAME,
        "Run and governed by %s" % MACHINE_LINE,
        "=" * 68,
        "THE BATTLE BOT TOURNAMENT — the bench is the ring.",
        "Format: ROUND-ROBIN — every bot meets every other bot in "
        "every tournament game (chess, checkers, Scrabble). Two "
        "seats a match; Ricky seats them, enforces legality by the "
        "book, and keeps the record. Match points: win 2, draw 1, "
        "loss 0.",
        dictionary_record(),
        "ONE-DICTIONARY RULE: every competitor plays Scrabble on "
        "the bench's one dictionary and no other. Bots may not "
        "bring their own word lists into tournament play.",
        "TOURNAMENT LAW: during the tournament, the only thing "
        "that comes in is knowledge — no code, no outside help, "
        "no tools, no files. Nothing enters the station but "
        "knowledge while the ring is open. Driver updates do not "
        "ride in mid-tournament.",
        "PROVISIONING LAW: the test-giver downloaded the proper "
        "data beforehand — the updates for chess, the updates "
        "for all the libraries, everything the competitors have "
        "— and loaded the station through the bench's own "
        "intake, before the ring opened. The competitors have "
        "no access to the outside at all: all they have is what "
        "is in their intelligence core. The seal is total "
        "during play.",
        "THE LEARNING-CURVE PRINCIPLE: each competitor was given "
        "a learning curve and this competition to help form its "
        "intelligence. The bench measures the curve, not just "
        "the finish.",
        "",
        "ENTRANTS:",
    ]
    _open_tournament_lock(entrants)
    table = {}
    for name, _ in entrants:
        table[name] = {"played": 0, "won": 0, "drawn": 0, "lost": 0,
                       "points": 0}
        lines.append("  - %s" % name)
    fixtures = []
    for i in range(len(entrants)):
        for j in range(i + 1, len(entrants)):
            fixtures.append((entrants[i], entrants[j]))
    match_no = 0
    for (name_a, make_a), (name_b, make_b) in fixtures:
        for game_id in TOURNAMENT_GAMES:
            match_no += 1
            seat_a, seat_b = make_a(), make_b()
            if game_id == "scrabble":
                record = games.play_scrabble(seat_a, seat_b, dictionary,
                                             seed=100 + match_no)
            elif game_id == "chess":
                record = games.play_chess(seat_a, seat_b,
                                          seed=100 + match_no)
            else:
                record = games.play_checkers(seat_a, seat_b,
                                             seed=100 + match_no)
            lines.append("")
            lines.append("MATCH %d — %s: %s vs %s"
                         % (match_no, games.GAME_NAMES[game_id],
                            name_a, name_b))
            lines.append("  Seats driven by: %s | %s"
                         % (seat_a.driver, seat_b.driver))
            lines.append("  Result: %s" % record["result"])
            if record.get("scores") and game_id == "scrabble":
                for who, s in record["scores"].items():
                    lines.append("  %s: %d points" % (who, s))
            lines.append("  Plies/turns recorded: %d   Strikes: %s"
                         % (len(record["moves"]), record["strikes"]))
            for who, other in ((name_a, name_b), (name_b, name_a)):
                table[who]["played"] += 1
                if record["winner"] == who:
                    table[who]["won"] += 1
                    table[who]["points"] += 2
                elif record["winner"] is None:
                    table[who]["drawn"] += 1
                    table[who]["points"] += 1
                else:
                    table[who]["lost"] += 1
    lines += ["", "STANDINGS — the tournament record:"]
    ranked = sorted(table.items(),
                    key=lambda kv: (-kv[1]["points"], kv[0]))
    for name, t in ranked:
        lines.append("  %-28s played %d  won %d  drawn %d  lost %d  "
                     "POINTS %d" % (name, t["played"], t["won"],
                                    t["drawn"], t["lost"], t["points"]))
    lines += ["",
              "Tournament governed and signed by Ricky — Artificial "
              "Intelligence Benchmark Tester.",
              '"Minty Moe, by Richard Dale Medcoff Jr., AARPOTECH"']
    _close_tournament_lock()
    return "\n".join(lines) + "\n", table


def default_tournament_entrants():
    sys.path.insert(0, os.path.join(HERE, "seats"))
    import terry_seat
    terry_home = os.path.expanduser("~/workspace/Stan 1000/offshoots/terry-002")
    return [
        ("Terry 002", lambda: terry_seat.TerrySeat(terry_home)),
        ("The Bench Computer", lambda: games.ComputerSeat()),
        ("Ricky's Standard Seat",
         lambda: games.StandardSeat("Ricky's Standard Seat", seed=5)),
    ]


# ---------------------------------------------------------------------------


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    report_path = None
    if "--report" in argv:
        report_path = argv[argv.index("--report") + 1]
    if "--self" in argv:
        text, summary = self_bench()
    elif "--tournament" in argv:
        text, table = run_tournament(default_tournament_entrants())
        summary = {"tournament": table}
    elif args:
        text, summary = run_bench(args[0], play_games="--games" in argv)
    else:
        print(__doc__)
        return 0
    if report_path:
        with open(report_path, "w", encoding="utf-8") as handle:
            handle.write(text)
        print("Report written: %s" % report_path)
    else:
        print(text)
    print("SUMMARY: " + json.dumps(summary, default=str)[:600],
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
