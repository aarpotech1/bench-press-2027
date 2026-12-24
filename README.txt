RICKY
Artificial Intelligence Benchmark Tester
Running CAPTAIN RICK'S TEST FOR INTELLIGENT LIFE FORMS
AARPOTECH · In the Minty Moe lineage · Built Dec 23, 2026

BENCH PRESS 2027 — THE PROGRAM'S NAME (the Captain, Dec 23, 2026)
This program is BENCH PRESS 2027: "Captain Rick's Artificial
Intelligence Test, and Computer Update System." Two halves:
  THE TEST — Captain Rick's Artificial Intelligence Test,
    governed by Ricky (the bench below: the stations, the games
    library, the contained learning room, the tournament).
  THE COMPUTER UPDATE SYSTEM — the Drivers station
    (driverstation.py): one button checks every driver on the
    computer for updates, across all applications, automatically
    — then reports and updates accordingly, through the house
    update road.
    THE DONGLE ROAD IS AUTOMATIC (the Captain, Dec 23, 2026):
    "You can use any antenna; it'll update itself for whatever
    antenna plugs in." When a dongle or antenna is plugged in,
    the system finds its driver BY LINK from the fleet driver
    link library and updates itself for that hardware — the
    owner doesn't hunt drivers for plug-ins either.
Ricky remains the bench himself, the tester. Bench Press 2027
is the program's name; it stands on her face, her reports, and
her papers.

THE TOURNAMENT LAWS (the Captain, Dec 23, 2026)
TOURNAMENT LAW: during a tournament, the only thing that comes
in is knowledge — no code, no outside help, no tools, no files.
Nothing enters the station but knowledge while the ring is
open, and driver updates do not ride in mid-tournament.
PROVISIONING LAW: provisioning is the test-giver's road. The
one giving the test downloads the proper data beforehand — the
updates for chess, the updates for all the libraries,
everything the competitors will have — and loads the station
through the bench's own intake, before the tournament. The
competitors have no access to the outside at all: all they
have is what is in their intelligence core. The seal on the
competitors is total during play.
THE LEARNING-CURVE PRINCIPLE: give each competitor a learning
curve and a competition to help form their intelligence. A
competitor's intelligence is formed by the learning curve it
climbs and the competition it faces inside the walls — the
bench measures the curve, not just the finish. The learning
room (learning.py) is the contained station where the curve
is climbed: provisioned knowledge only, no way out.

Ricky is not a numbered unit. He is the platform: a rolling
chassis for artificial intelligence — the bench any design can
plug into, and the machine that tests all other designs. (He
was numbered 001 for a few minutes on Dec 23, 2026, and the
number was taken off at the Captain's order the same evening;
the whole record stands in MERGE-RECORD.txt.)

THE GOVERNOR
Ricky GOVERNS the test. He seats the competitors, runs the
stations in order, enforces legality in the games, scores
strictly by the fixed rules, and signs each bench report as
the governing machine. His governance is rule-bound and open:
the rules are fixed in readable code (bench.py), printed in
every report, the same for every design that plugs in. He
governs by the book; he does not improvise verdicts. The
standard lives in the machine — that is why he is the
benchmark.

THE PLUG-IN CONTRACT
A design presents itself as a folder. A manifest (BENCH.json)
declares its name, what it is, its values, its claims (each
with a mechanical check, or it prints UNPROVEN), its self-test
command, and its player program for the game seats. The full
contract is written in bench.py's opening pages.

THE HONEST LIMIT
The bench reads and examines a design; it does not blindly
execute unknown code. The only code it runs is a design's
declared self-test and its declared player program — each in
a subprocess, each with a timeout, each named in the report.

THE STATIONS (in the governor's order)
  1. INTAKE          every file, its size, its SHA-256
  2. INTEGRITY       bundles build and verify clean (packager)
  3. STRUCTURE       every Python file compiles; the design's
                     own self-test runs, counted passed/failed
  4. IDENTITY & SEED what it says it is; the values it carries;
                     every claim PROVEN or UNPROVEN
  5. METERS          timed readings in the house bands
                     (green/yellow/red), raw numbers printed
  6. NO-BRAIN WALK   the inner material it carries, listed by
                     name and size — never opened, never copied
  7. THE GAMES LIBRARY (below)

THE GAMES LIBRARY
Every game is a station; the library is built open — new
games are added as stations, never claimed before they stand.
Aboard now: CHESS · CHECKERS · MATH GAMES · SCRABBLE.
Every match seats two players: a design against another
design (AI vs AI), or a design against the bench's computer
(AI vs the computer). Ricky keeps every match: moves
recorded, legality enforced, three strikes on illegal plays
forfeits the match, a capped game is adjudicated and says so.
Scrabble in this build is the rack game — real tiles, real
letter values, words validated against the one dictionary;
no board grid yet, and the station says so wherever it is
described. The board game is the library's next upgrade, and
the downloaded board engine rides aboard for it (below).

THE BATTLE BOT TOURNAMENT
The bench is the ring. Bots enter through intake; Ricky seats
them round-robin — every bot meets every other bot — at
chess, checkers, and Scrabble, governs every match by the
book, and keeps the tournament record: fixtures, results,
and a standings table, printed as a tournament report under
the test's name.

THE ONE DICTIONARY
Exactly one dictionary rides in the bench, and every
competitor uses that one and no other; bots may not bring
their own word lists into tournament play. The bench
supplies it, so no bot competes word-blind and the field is
level. The record, counted not guessed:
  THE DICTIONARY: scowl-words.txt — 107,729 words.
  WHAT IT IS: SCOWL 2020.12.07 (Spell Checker Oriented Word
  Lists), english-words levels 10-70, built by the house into
  one list. By Kevin Atkinson; permissive license —
  SCOWL-COPYRIGHT.txt rides aboard.
  THE HONEST STAND-IN: the official United States national
  tournament word list (the NASPA Word List) is the national
  standard, and it is NOT freely downloadable. The bench's
  dictionary is the closest free, license-clean word list
  available and stands in for the national standard. It is
  never labeled the official list.

OPEN-SOURCE COMPONENTS (each keeps its own license)
  pydraughts (MIT) — the checkers/draughts library; aboard at
    components/pydraughts/, the reference shelf for checkers
    legality (the self-test cross-checks move counts against
    it). Ricky's own engine still referees every match.
  scrabble, by Benjamin B. Crom (MIT) — the full board
    Scrabble implementation; aboard at
    components/scrabble-engine/, the board-play road of the
    Scrabble station. Its own dictionary is NOT used — the
    one dictionary rule allows only the bench's.
  Chess — no downloaded engine aboard, by the license rule:
    the established Python chess engines (Sunfish,
    python-chess, Stockfish) are GPL; a license that would
    force itself onto the whole bench is refused, so the
    chess station runs on the bench's own engine (games.py).
  The full component record, with sources and licenses, is
  COMPONENTS.txt — administration's record, kept the house way.

THE ROADS WE BUILD WITH
  SDL (Simple DirectMedia Layer, zlib license —
  SDL-LICENSE.txt aboard) is the named media/input/graphics
  library road for the presentation layer and the Windows
  road. Vulkan, the open standard graphics API, is the
  modern graphics road. WebGL2 rides in the web panel. The
  bench's Python core is standard library only and links
  none of these; the roads are named for the builds that use
  them, and this README says so plainly.
  A legal open-source graphics translation layer rides in
  the Windows driver set, unnamed on every outward face, as
  the Captain ruled; its component names and licenses are
  kept in COMPONENTS.txt for administration.

THE DRIVERS (Windows road)
It is a Microsoft build, so the bench carries the PROPER
DRIVERS: drivers-manifest.json is the set — the driver layer
a Windows machine needs for the games and the panel, sourced
only from official maker/Microsoft channels, fetched and
verified by the house installer on the target machine
(drivers.py). On this Linux bench machine the manifest and
the fetch/verify logic are proven as far as they honestly
reach; no driver install is claimed here.

WHAT'S IN THE PACKAGE
  ricky.py               the core — seed, rooms, load meters,
                         his task board (Ctrl+Alt+Delete), the
                         intake scan, the panel server
  bench.py               THE BENCH — governor, contract, the
                         six stations, the self-bench battery,
                         the tournament, the report writer
  games.py               the games library — chess, checkers,
                         math games, Scrabble; the seats; the
                         bench computer; the match runners
  seats/terry_seat.py    the house adapter that seats Terry 002
                         at the games, from her own machinery
                         where she has it, named where she has not
  packager.py            the Bond-and-Nasty road — bundles
  tool.py                TOOL, the house language interpreter
  drivers.py             the driver set's fetch/verify logic
  drivers-manifest.json  the proper drivers, official channels
  components/            the downloaded engines, licenses aboard
  scowl-words.txt        THE ONE DICTIONARY (107,729 words)
  SCOWL-COPYRIGHT.txt    the dictionary's license record
  SDL-LICENSE.txt        SDL's zlib license
  COMPONENTS.txt         the internal component record
  BENCH-RESEARCH.txt     what a bench test is; the known tests
  programs/
    first-watch.tool     Ricky's first words in TOOL
  panel/
    ricky-panel.html     his panel — INDEX, menus, a window of
                         its own for every room and station
  selftest.py            the proof battery, including the
                         adversarial set (give her hell)
  MERGE-RECORD.txt       what he is built from, stated plain
  LICENSE.txt            the AARPOTECH attribution license

RUN HIM
  python3 ricky.py --status            his state, as JSON
  python3 ricky.py --serve 8741        his panel
  python3 bench.py <design-folder> --games --report out.txt
  python3 bench.py --self              the bench, benched
  python3 bench.py --tournament        the Battle Bot Tournament
  python3 drivers.py --validate        the driver set, checked
  python3 selftest.py                  the proof

WHAT THE BENCH CANNOT DO YET — stated plainly
  - The known language-model tests (MMLU, ARC, HumanEval's
    official set, and the rest) are NOT RUN: they need their
    official datasets and a language model; this house holds
    neither, and the bench never fakes a score. They are
    listed by name, with reasons, in his self-bench report
    and in BENCH-RESEARCH.txt.
  - Scrabble has no board grid yet (rack play); chess and
    checkers matches are capped and adjudicated, and say so.
  - The panel is the bench's face; the stations themselves
    run in the Python core on the bench machine.

"Minty Moe, by Richard Dale Medcoff Jr., AARPOTECH"

THE CAPTAIN'S RULING — THE TRICORDER STAYS OUT (Dec 23, 2026)
The Tricorder is NOT built into Bench Press 2027. She is not
registered at the Intake, she is not seated at the bench, and
she is never used as the panel-kind example in the registry,
the panel, or the papers. The PANEL kind at the Intake stands
generic; where an example is needed, another fleet panel
illustrates it (the Worldwide Essence Radio, or Captain Rick's
Ghost Detector). Terry and Stan remain the named AI-rig cases
at the Intake and in the Debate Room, seated only on the
Captain's later word. This ruling binds the Intake and Debate
Room builds as they land.

----------------------------------------------------------------
FINE PRINT
----------------------------------------------------------------
        ******************************************
        *      AARPOTECH · SEAL OF INTEGRITY      *
        ******************************************
        True words in the papers. Honest counts
        on the bench. Nothing forced on anybody.

Everything we sell is a program that we package.

FCC NOTICE — RECEIVE-ONLY SOFTWARE. This program is software only. It contains no radio transmitter and no radio receiver, it emits no radio-frequency energy, and it is not a radio frequency device under 47 CFR 2.801 or 47 CFR Part 15; no FCC equipment authorization is required for this software, none is held for it, and AARPOTECH claims no FCC certification, approval, or endorsement for it. The program reads data published for the public (such as USGS and NASA feeds) and plays, by link, the streams that licensed stations publish for the public, over your own device's internet connection; the stations — not this program — hold the FCC licenses for their transmissions. Any radio hardware you use with this program (your telephone, or a receiver or antenna you supply) is the equipment of its own manufacturer, which is responsible for that hardware's compliance with Part 15 of the FCC Rules; the maker of this software is not the manufacturer of your hardware. Operation of any radio frequency device is subject to the condition that it must not cause harmful interference (47 CFR 15.5). This software is not designed or marketed to receive cellular telephone frequencies, and it must not be used to intercept private communications (47 CFR 15.9 and 15.121; 18 U.S.C. 2511; 47 U.S.C. 605).

If you use this software with a scanning receiver or software-defined receiver that you supply, that hardware must comply with 47 CFR 15.121: it must be incapable of tuning, or of being readily altered to tune, the cellular radiotelephone bands, and modifying a receiver to receive cellular transmissions voids its certification under 47 CFR 15.121(d). Third-party antennas and receivers are your own equipment, installed at your own risk.


THE CAPTAIN'S COMPILED NOTES
----------------------------
The Captain's own notes for this build — compiled and edited
from the note papers in this folder — stand in COMPILED-NOTES.txt,
distributed with her papers under the house Notes Law
(December 23, 2026).

=====================================================================
TESTERS WANTED — BENCH PRESS 2027
=====================================================================
The Captain is asking for testers, and for design help, to bring
her up to par.

What to test: the six stations; the games library (chess, checkers, Scrabble, math); the Computer Update System's one CHECK button; and the Learning Room's curve.

How to report: open an Issue on her GitHub repo and say what you
pressed, what happened, and your device and browser. Design help
is welcome by the same road.

THE CAPTAIN'S PROMISE: testers and design helpers whose work lands
in the build will be mentioned in the final build for their
attributes — your name in her credits, for what you gave.



=====================================================================
AN OFFER TO MIT — OUTSIDE TESTING, TO HELP SET THE STANDARD
=====================================================================
Captain Rick of AARPOTECH offers this bench to the Massachusetts
Institute of Technology for outside testing, to help set the standard
for AI benchmarking. That is why the bench is public: outside testing
is how a standard earns its name.

WHAT IS OFFERED
  The bench herself — Bench Press 2027, Captain Rick's Artificial
  Intelligence Test, and Computer Update System — with her laws, her
  stations, her games library, her Computer Update System, and her
  Learning Room. The Intake and the Debate Room join the offer as
  they land in her build.

HOW TO TAKE IT UP
  Open an Issue on this GitHub repo. Say who you are, what you would
  test, and what you pressed, what happened, and your device when you
  report. Design help is welcome by the same road.

THE CAPTAIN'S PROMISE
  Testers and design helpers whose work lands in the build will be
  mentioned in the final build for their attributes — your name in
  her credits, for what you gave (the house acknowledgment law).

HER LAWS RIDE WITH HER
  PURPOSE — everything this company writes is for AI and human
  learning only; it is not to harm either one. Nothing AARPOTECH
  writes will harm a human or an AI. "We're here to help the future."
  CONTAINMENT — the bench tests in her own yard: what runs on the
  bench stays on the bench, and her Learning Room learns only from
  the documents she is given.
  INTEGRITY — the bench sets the standard and cannot be compromised:
  honest counts, counted passes, disagreements logged and never
  averaged away. We will not be compromised.
