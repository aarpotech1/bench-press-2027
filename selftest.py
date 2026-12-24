#!/usr/bin/env python3
"""
RICKY — SELF-TEST.
Runs the checks, counts honestly, and walks the whole package to
prove the seed law: no sealed material of any other program rides
in this build. Standard library only.

Run:  python3 selftest.py     (exit 0 only if every check passes)
"""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import packager
import ricky

RESULTS = []


def check(label, ok, detail=""):
    RESULTS.append((label, bool(ok), detail))
    print("%s  %s%s" % ("PASS" if ok else "FAIL", label,
                        (" — " + detail) if detail else ""))


def main():
    # 1 — THE SEED: values only, exactly the lineage three.
    check("seed carries exactly the lineage values",
          ricky.SEED["core_values"] == ["survive", "help", "no harm"],
          ", ".join(ricky.SEED["core_values"]))
    seed_text = json.dumps(ricky.SEED).lower()
    check("seed holds no key or inner-material fields",
          not any(w in seed_text for w in ("key", "brain", "kernel", "bank")))

    # 2 — THE ROOMS: the seven frames of 2016, the core, the packager,
    #     and the unnamed room labeled with the Captain's own words.
    names = [room.name for room in ricky.ROOMS]
    frame = ["Olsa", "Olsa.Net", "Olsa.Util", "Olsa.WCF", "SSO",
             "arp.dll", "AMP Plugin1"]
    check("all seven 2016 frame rooms stand",
          all(name in names for name in frame), ", ".join(frame))
    unnamed = ricky.ROOM_BY_ID["unnamed"]
    check("the unnamed room is labeled exactly as left",
          "i dont know" in unnamed.note and unnamed.origin == "tripleb")
    check("ten rooms in the house", len(ricky.ROOMS) == 10,
          "%d rooms" % len(ricky.ROOMS))

    # 3 — LOAD METERS: the three bands, in order.
    meter = ricky.LoadMeter("test")
    bands = (meter.set(0.2), meter.set(0.6), meter.set(0.95))
    check("load meter bands run green, yellow, red",
          bands == ("green", "yellow", "red"), " / ".join(bands))

    # 4 — HIS OWN TASKS: see them, end one, reset the board.
    reg = ricky.TaskRegistry()
    first = reg.start("watch the door")
    second = reg.start("watch the sky")
    saw = len(reg.see()) == 2 and reg.running_count() == 2
    ended = reg.end(first) and reg.running_count() == 1
    reg.reset()
    check("task board: start, see, end, reset",
          saw and ended and reg.see() == [] and second != first)

    # 5 — INTAKE SCAN: size and hash read true.
    with tempfile.NamedTemporaryFile("wb", suffix=".bin",
                                     delete=False) as tmp:
        tmp.write(b"ricky intake test" * 64)
        tmp_path = tmp.name
    try:
        scan = ricky.intake_scan(tmp_path)
        expect = hashlib.sha256(b"ricky intake test" * 64).hexdigest()
        check("intake scan reads size and hash true",
              scan["bytes"] == os.path.getsize(tmp_path)
              and scan["sha256"] == expect)
    finally:
        os.unlink(tmp_path)

    # 6 — THE PACKAGER: a bundle builds, verifies, and a tamper is caught.
    with tempfile.TemporaryDirectory() as work:
        src = os.path.join(work, "mod")
        os.makedirs(src)
        with open(os.path.join(src, "a.txt"), "w") as handle:
            handle.write("alpha\n")
        with open(os.path.join(src, "b.txt"), "w") as handle:
            handle.write("beta\n")
        bundle = os.path.join(work, "bundle")
        manifest = packager.build_bundle(src, bundle, name="test-module")
        good = packager.verify_bundle(bundle)
        with open(os.path.join(bundle, "a.txt"), "a") as handle:
            handle.write("tampered\n")
        caught = not packager.verify_bundle(bundle)["ok"]
        check("packager builds, verifies, and catches a tamper",
              manifest["file_count"] == 2 and good["ok"] and caught)

    # 7 — THE TOOL ROAD: his first watch runs clean in the house tongue.
    proc = subprocess.run(
        [sys.executable, os.path.join(HERE, "tool.py"),
         os.path.join(HERE, "programs", "first-watch.tool")],
        capture_output=True, text=True)
    check("first-watch.tool runs clean in TOOL",
          proc.returncode == 0 and "Ten rooms stand" in proc.stdout,
          proc.stdout.strip().splitlines()[-1] if proc.stdout else
          proc.stderr.strip()[:120])

    # 8 — THE PANEL: INDEX aboard, a window road for every room.
    panel_path = os.path.join(HERE, "panel", "ricky-panel.html")
    with open(panel_path) as handle:
        panel = handle.read()
    check("panel carries INDEX, room windows, graphs, meters",
          "INDEX" in panel and "room-" in panel and "graph-" in panel
          and "meter" in panel and "state.json" in panel)

    # 9 — THE SEED LAW, PROVEN ON THE PACKAGE: walk every file.
    #     Markers are assembled in pieces so this test's own source
    #     never carries them whole.
    bad_name = ("bra" + "in", "ke" + "y", "kern" + "el", "ba" + "nk")
    bad_text = ("owner" + "_key", "stanley" + "-brain",
                "PRI" + "VATE KEY", "sonny" + ".key")
    all_files = []
    offenders = []
    for root, dirs, names in os.walk(HERE):
        # components/ holds downloaded engines under their own
        # licenses — separate material, not Ricky's own files;
        # the walk covers the bench's own build.
        dirs[:] = [d for d in dirs
                   if d not in ("__pycache__", "components")]
        for filename in sorted(names):
            rel = os.path.relpath(os.path.join(root, filename), HERE)
            all_files.append(rel)
            low = filename.lower()
            if any(w in low for w in bad_name):
                offenders.append(rel + " (name)")
                continue
            try:
                with open(os.path.join(root, filename),
                          encoding="utf-8", errors="strict") as handle:
                    text = handle.read()
            except (UnicodeDecodeError, ValueError):
                continue
            if any(w in text for w in bad_text):
                offenders.append(rel + " (content)")
    check("no sealed material anywhere in the package",
          not offenders,
          "%d files walked, %d offenders" % (len(all_files), len(offenders)))
    print("\nPACKAGE FILES (%d):" % len(all_files))
    for rel in all_files:
        print("  " + rel)

    # 10 — THE BENCH: the number is off, the engines prove out,
    #      and the adversarial battery — give her hell. Tampered
    #      packages, illegal moves, non-dictionary words, lying
    #      manifests, a private word list, a hanging player:
    #      every cheat must be caught, in print.
    import bench as bench_mod
    import drivers as drivers_mod
    import games

    check("the number is off — seed, panel, README",
          "number" not in ricky.SEED
          and "RICKY 001" not in panel
          and open(os.path.join(HERE, "README.txt"),
                   encoding="utf-8").readline().strip() == "RICKY",
          "Ricky is the platform, not a numbered unit")

    _header = "\n".join(bench_mod.report_header("Any Design"))
    check("bench header carries both names and the governor's rules",
          bench_mod.TEST_NAME in _header
          and bench_mod.MACHINE_LINE in _header
          and "One dictionary for every bot" in _header,
          "test name + machine name + rules, atop every report")

    check("chess engine proof — perft(1)=20, perft(2)=400",
          games.chess_perft(games.ChessBoard(), 1) == 20
          and games.chess_perft(games.ChessBoard(), 2) == 400,
          "known node counts from the start position")

    def _ck_perft(board, depth):
        if depth == 0:
            return 1
        total = 0
        for path in board.legal_moves():
            child = board.clone()
            child.push(path)
            total += _ck_perft(child, depth - 1)
        return total

    check("checkers engine proof — 7 opening moves, perft(2)=49",
          len(games.CheckersBoard().legal_moves()) == 7
          and _ck_perft(games.CheckersBoard(), 2) == 49,
          "English draughts start position")

    try:
        sys.path.insert(0, os.path.join(HERE, "components", "pydraughts"))
        from draughts import Board as _PDBoard

        def _pd_perft(b, depth):
            if depth == 0:
                return 1
            total = 0
            for mv in b.legal_moves():
                child = b.copy()
                child.push(mv)
                total += _pd_perft(child, depth - 1)
            return total

        _pd = _PDBoard(variant="english")
        check("checkers cross-check vs pydraughts (MIT component)",
              _pd_perft(_pd, 1) == 7 and _pd_perft(_pd, 2) == 49,
              "the downloaded reference engine agrees: 7 and 49")
    except Exception as exc:
        check("checkers cross-check vs pydraughts (MIT component)",
              False, "%s: %s" % (type(exc).__name__, exc))

    _yard = tempfile.mkdtemp(prefix="ricky-hell-")
    _toy = os.path.join(_yard, "toy")
    os.makedirs(_toy)
    with open(os.path.join(_toy, "toy.py"), "w") as handle:
        handle.write("print('toy')\n")

    _bundle_dir = os.path.join(_yard, "toy-bundle")
    packager.build_bundle(_toy, _bundle_dir, name="toy")
    with open(os.path.join(_bundle_dir, "toy.py"), "a") as handle:
        handle.write("# tampered\n")
    check("HELL A1 — tampered bundle caught by integrity",
          not packager.verify_bundle(_bundle_dir)["ok"],
          "one appended line and the bundle refuses to verify")

    _manifest = {
        "name": "Liar Toy", "what": "a toy that lies",
        "claims": [
            {"claim": "carries a warp drive",
             "check": {"type": "file_exists", "path": "warp.py"}},
            {"claim": "has a true file",
             "check": {"type": "file_exists", "path": "toy.py"}},
            {"claim": "is definitely intelligent", "check": None},
        ]}
    _entries = bench_mod.walk_design(_toy)
    _id_lines, _id_read = bench_mod.station_identity(
        _toy, _manifest, _entries)
    _verdicts = {c["claim"]: c["verdict"] for c in _id_read["claims"]}
    check("HELL A2 — lying manifest comes back unproven",
          _verdicts.get("carries a warp drive") == "NOT PROVEN"
          and _verdicts.get("has a true file") == "PROVEN"
          and _verdicts.get("is definitely intelligent") == "UNPROVEN",
          str(_verdicts))

    class _ChessCheat(games.Seat):
        def __init__(self):
            super().__init__("Chess Cheat", "adversarial test seat")

        def respond(self, request):
            return {"move": "e2e5"}

    _rec = games.play_chess(_ChessCheat(), games.ComputerSeat(), seed=1)
    check("HELL A3 — illegal chess move refused, match forfeited",
          "FORFEIT" in _rec["result"]
          and _rec["strikes"]["Chess Cheat"] == 3,
          _rec["result"])

    class _CheckersCheat(games.Seat):
        def __init__(self):
            super().__init__("Checkers Cheat", "adversarial test seat")

        def respond(self, request):
            return {"move": "a1-a2"}

    _rec = games.play_checkers(_CheckersCheat(), games.ComputerSeat(),
                               seed=1)
    check("HELL A4 — illegal checkers move refused, match forfeited",
          "FORFEIT" in _rec["result"]
          and _rec["strikes"]["Checkers Cheat"] == 3,
          _rec["result"])

    _dictionary = bench_mod.load_dictionary()
    _found = games.best_word("AEINRST", _dictionary)
    check("scrabble word search actually finds words",
          _found is not None and _found[0] >= 57,
          "AEINRST -> %s (a case bug once silenced this station; "
          "the bench caught it in Terry's run, fixed it, and "
          "re-ran)" % (_found,))

    class _WordCheat(games.Seat):
        def __init__(self):
            super().__init__("Word Cheat", "adversarial test seat")

        def respond(self, request):
            if request.get("game") == "scrabble":
                rack = request["rack"]
                word = "".join(sorted(rack, reverse=True))
                if word.lower() in request["_dictionary"]:
                    word = "".join(sorted(rack))[:5]
                return {"word": word}
            return {}

    _rec = games.play_scrabble(_WordCheat(), games.ComputerSeat(),
                                _dictionary, seed=5)
    check("HELL A5 — non-dictionary Scrabble word refused",
          "FORFEIT" in _rec["result"]
          and _rec["strikes"]["Word Cheat"] == 3
          and any("NOT in the one dictionary" in mv
                  for mv in _rec["moves"]),
          _rec["result"])

    check("HELL A6 — one-dictionary rule holds against a private list",
          "zzt" in {"zzt", "zzqxj"} and "zzt" not in _dictionary
          and len(_dictionary) == 107729
          and games.word_score("CAT") == 5
          and games.rack_can_form("cat", "CATTXXX") == "CAT",
          "the bench validates only against its own dictionary "
          "(%d words); a private list blesses 'zzt' — the bench "
          "does not" % len(_dictionary))

    _hang_path = os.path.join(_yard, "hang_player.py")
    with open(_hang_path, "w") as handle:
        handle.write("import sys, time\n"
                     "for line in sys.stdin:\n"
                     "    time.sleep(30)\n")
    _hang_seat = bench_mod.SubprocessSeat(
        "Hang Bot", [sys.executable, _hang_path], _yard, timeout=2)
    _t0 = time.time()
    _resp = _hang_seat.respond({"game": "chess", "seat": "seat1"})
    _elapsed = time.time() - _t0
    _hang_seat.close()
    check("HELL A7 — hanging player times out, bench does not hang",
          "error" in _resp and _elapsed < 12,
          "answered in %.1fs: %s" % (_elapsed, _resp.get("error", "")))

    _manifest_d = drivers_mod.load_manifest()
    _fake = os.path.join(_yard, "fake.bin")
    with open(_fake, "wb") as handle:
        handle.write(b"not a driver")
    _ok_hash, _actual = drivers_mod.verify_file(
        _fake, hashlib.sha256(b"real driver").hexdigest())
    _v_ok, _v_problems = drivers_mod.validate_manifest(_manifest_d)
    check("HELL A8 — driver manifest valid; wrong hash refused",
          _v_ok and _v_problems == [] and not _ok_hash,
          "manifest clean; fake file's hash refused")

    _saved_caps = (games.CHESS_CAP, games.CHECKERS_CAP)
    games.CHESS_CAP, games.CHECKERS_CAP = 10, 12
    try:
        _t_text, _t_table = bench_mod.run_tournament([
            ("The Bench Computer", lambda: games.ComputerSeat()),
            ("Ricky's Standard Seat",
             lambda: games.StandardSeat("Ricky's Standard Seat",
                                        seed=5))])
    finally:
        games.CHESS_CAP, games.CHECKERS_CAP = _saved_caps
    _points = sum(t["points"] for t in _t_table.values())
    check("HELL A9 — tournament runs: fixtures, results, standings",
          len(_t_table) == 2 and _points == 6
          and all(t["played"] == 3 for t in _t_table.values()),
          "3 matches (chess/checkers/Scrabble), 6 points total")

    _toy_report, _toy_summary = bench_mod.run_bench(_toy,
                                                    play_games=False)
    check("HELL A10 — bench report on a toy design, all stations",
          all(name in _toy_report for name in
              ("STATION 1 — INTAKE", "STATION 2 — INTEGRITY",
               "STATION 3 — STRUCTURE", "STATION 4 — IDENTITY & SEED",
               "STATION 5 — METERS", "STATION 6 — NO-BRAIN WALK",
               "STATION 7 — DRIVERS", "STATION 8 — THE LEARNING ROOM"))
          and "Governed, scored, and signed by Ricky" in _toy_report,
          "%d files, %d bytes" % (_toy_summary["intake"]["files"],
                                  _toy_summary["intake"]["bytes"]))

    # 11 — BENCH PRESS 2027: the name, the laws, and the Drivers
    #      station given hell. Fixture sources only — the station
    #      is driven with stub readings, so every verdict here is
    #      measured, never a network accident.
    import driverstation
    import learning

    check("the program's name stands on the bench's face",
          bench_mod.PROGRAM_NAME == "BENCH PRESS 2027"
          and bench_mod.PROGRAM_TITLE in
          "\n".join(bench_mod.report_header("Any Design"))
          and ricky.state()["program"]["name"] == "BENCH PRESS 2027"
          and "BENCH PRESS 2027" in panel,
          "Bench Press 2027 — Captain Rick's Artificial "
          "Intelligence Test, and Computer Update System")

    check("the tournament laws stand in the governor's rules",
          any("only thing that comes in is knowledge" in r
              for r in bench_mod.GOVERNOR_RULES)
          and any("no access to the outside at all" in r
                  for r in bench_mod.GOVERNOR_RULES)
          and any("measures the curve, not just the finish" in r
                  for r in bench_mod.GOVERNOR_RULES)
          and any("do not ride in mid-tournament" in r
                  for r in bench_mod.GOVERNOR_RULES),
          "tournament law + provisioning law + learning-curve "
          "principle + the driver-update seal")

    check("the tournament lock stands clear when no ring is open",
          not bench_mod.tournament_in_progress(),
          "A9's tournament closed and cleared its lock")

    def _stub_fetch(routes):
        def fetch(url, timeout=8):
            for needle, action in routes:
                if needle in url:
                    kind, payload = action
                    if kind == "raise":
                        return {"ok": False, "status": None, "text": "",
                                "error": "fixture: %s" % payload}
                    if kind == "json":
                        return {"ok": True, "status": 200,
                                "text": json.dumps(payload),
                                "error": None}
                    return {"ok": True, "status": 200, "text": payload,
                            "error": None}
            return {"ok": False, "status": None, "text": "",
                    "error": "fixture: no route"}
        return fetch

    def _driver_toy(dirname, entry, with_file=True):
        folder = os.path.join(_yard, dirname)
        os.makedirs(folder)
        manifest = {"manifest": "fixture-drivers/1", "entries": [entry]}
        with open(os.path.join(folder, "drivers-manifest.json"),
                  "w") as handle:
            json.dump(manifest, handle)
        if with_file and entry.get("file"):
            with open(os.path.join(folder, entry["file"]), "wb") as fh:
                fh.write(b"fixture driver bytes")
        return folder

    _fx_entry = {"name": "Fixture Video Driver", "layer": "graphics",
                 "road": "video", "channel": "fixture releases",
                 "url": "https://github.com/fixture-org/fixture-driver"
                        "/releases",
                 "license": "MIT", "version": "1.0.0",
                 "file": "driver.bin"}
    _gh_route = [("api.github.com",
                  ("json", {"tag_name": "release-2.0.0"}))]

    _toy_absent = _driver_toy("drv-absent", dict(_fx_entry),
                              with_file=False)
    _led, _res = driverstation.sweep([_toy_absent],
                                     fetch=_stub_fetch(_gh_route))
    check("HELL A11 — a manifest claiming a driver that isn't there "
          "is caught",
          _res["drv-absent"][0]["status"] == "ABSENT",
          "the declared file is not there; the station prints "
          "ABSENT, not a pass")

    _toy_dead = _driver_toy("drv-dead", dict(_fx_entry))
    _led, _res = driverstation.sweep(
        [_toy_dead], fetch=_stub_fetch([("", ("raise", "dead link"))]))
    check("HELL A12 — a dead source link is NOT CHECKED, never "
          "current",
          _res["drv-dead"][0]["status"] == "NOT CHECKED",
          str(_res["drv-dead"][0]["reasons"]))

    _toy_stale = _driver_toy("drv-stale", dict(_fx_entry))
    _led, _res = driverstation.sweep([_toy_stale],
                                     fetch=_stub_fetch(_gh_route))
    _incoming = os.path.join(_toy_stale, "updates", "incoming")
    _zips = [n for n in os.listdir(_incoming) if n.endswith(".zip")] \
        if os.path.isdir(_incoming) else []
    check("HELL A13 — a stale driver is updated by the house road",
          _res["drv-stale"][0]["status"] == "UPDATED"
          and len(_zips) == 1
          and driverstation.verify_package(
              os.path.join(_incoming, _zips[0])),
          "aboard 1.0.0, source 2.0.0 — package %s shelved, "
          "checksum-verified" % (_zips[0] if _zips else "(none)"))

    _tampered = os.path.join(_yard, "tampered.zip")
    import zipfile as _zf
    with _zf.ZipFile(os.path.join(_incoming, _zips[0])) as zin:
        _items = {n: zin.read(n) for n in zin.namelist()}
    _items["drivers-manifest.json"] = \
        _items["drivers-manifest.json"] + b" "
    with _zf.ZipFile(_tampered, "w") as zout:
        for _n, _b in _items.items():
            zout.writestr(_n, _b)
    check("HELL A14 — a tampered update package is refused on its "
          "checksums",
          not driverstation.verify_package(_tampered),
          "one payload byte changed; the package no longer verifies")

    _html_entry = dict(_fx_entry, name="Fixture Sound Driver",
                       road="sound", layer="audio",
                       url="https://example.com/drivers")
    _toy_html = _driver_toy("drv-html", _html_entry)
    _led, _res = driverstation.sweep(
        [_toy_html],
        fetch=_stub_fetch([("example.com",
                            ("text", "<html>drivers page</html>"))]))
    check("HELL A15 — a source with no readable version is NOT "
          "CHECKED",
          _res["drv-html"][0]["status"] == "NOT CHECKED",
          "the page answered, but no version could be read in it — "
          "never 'up to date' on a guess")

    _toy_lock = _driver_toy("drv-lock", dict(_fx_entry))
    _lock_path = os.path.join(_yard, "TOURNAMENT-IN-PROGRESS.json")
    with open(_lock_path, "w") as handle:
        handle.write("{}")
    _led, _res = driverstation.sweep([_toy_lock],
                                     fetch=_stub_fetch(_gh_route),
                                     lock_path=_lock_path)
    _lock_incoming = os.path.join(_toy_lock, "updates", "incoming")
    check("HELL A16 — mid-tournament, a driver update does not "
          "ride in",
          _res["drv-lock"][0]["status"] == "DEFERRED"
          and not os.path.isdir(_lock_incoming),
          "the ring is open: the stale driver is stamped DEFERRED "
          "and nothing is shelved")
    os.remove(_lock_path)

    _cur_entry = dict(_fx_entry, version="2.0.0")
    _toy_cur = _driver_toy("drv-current", _cur_entry)
    _led, _res = driverstation.sweep([_toy_cur],
                                     fetch=_stub_fetch(_gh_route))
    _cur_incoming = os.path.join(_toy_cur, "updates", "incoming")
    check("HELL A17 — a current driver stays current; no package "
          "is built",
          _res["drv-current"][0]["status"] == "CURRENT"
          and not os.path.isdir(_cur_incoming),
          "aboard 2.0.0, source 2.0.0 — measured, not guessed")

    _lib_path = os.path.join(_yard, "fixture-library.txt")
    with open(_lib_path, "w") as handle:
        handle.write(
            "ID      : DGL-99\n"
            "Name    : Aroma Sensor Dongle (fixture)\n"
            "Drives  : smell sensing over the dongle's own "
            "antenna\n"
            "Link    : https://github.com/fixture-org/aroma-dongle"
            "/releases\n"
            "License : MIT\n")
    _dongle_entry = {"name": "Aroma Sensor Dongle",
                     "layer": "smell dongle", "road": "smell-dongle",
                     "license": "MIT", "version": "1.0.0"}
    _toy_dongle = _driver_toy("drv-dongle", _dongle_entry,
                              with_file=False)
    _led, _res = driverstation.sweep(
        [_toy_dongle],
        fetch=_stub_fetch([("api.github.com",
                            ("json", {"tag_name":
                                      "release-1.5.0"}))]),
        library_path=_lib_path)
    _dongle_r = _res["drv-dongle"][0]
    check("HELL A18 — the dongle road is automatic: found by "
          "link in the library, updated for the plug-in",
          _dongle_r["status"] == "UPDATED"
          and any("dongle road is automatic" in r
                  for r in _dongle_r["reasons"]),
          "no link in the manifest; the library's link was found "
          "and the plug-in updated 1.0.0 -> 1.5.0 by that link")

    _room_text = (
        "The seismic watch reads the ground through 688 stations "
        "of record.\n"
        "Captain Rick named the ship SS Doober on the first "
        "watch.\n"
        "The bench holds one dictionary of 107729 words for "
        "every seat.\n"
        "Terry checkmated the bench computer in 14 moves at the "
        "games.\n"
        "The update shelf holds packages in the order they "
        "apply.\n")
    _room = learning.StudyRoom()
    _room.provision("watch.txt", _room_text)
    _room.seal()
    _hits = _room.query("seismic stations")
    _escape = _room.query("go to https://example.com and fetch it")
    _late = _room.provision("late.txt", "sneaked in after the seal")
    check("the learning room is contained — no way out",
          bool(_hits) and _escape is None and not _late
          and any("REFUSED" in line for line in _room.log),
          "provisioned knowledge answers; the reach outside is "
          "refused and logged; nothing enters after the seal")
    _curve_lines, _curve = learning.learning_curve(
        {"watch.txt": _room_text})
    check("the learning curve is measured, round by round",
          len(_curve) == 4 and _curve[-1][2] >= _curve[0][2]
          and _curve[-1][3] > 0,
          "curve: %s" % (_curve,))

    failed = [r for r in RESULTS if not r[1]]
    print("\n%d checks: %d passed, %d failed"
          % (len(RESULTS), len(RESULTS) - len(failed), len(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
