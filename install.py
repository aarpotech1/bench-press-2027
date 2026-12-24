"""BENCH PRESS 2027 — the house installer.

The micro-install road: this seed is small; it copies the program
from this folder into the owner's chosen home (default:
~/BenchPress2027, or the folder named on the command line),
verifies every copied file's SHA-256 against its source, and
writes the install record (.benchpress-manifest.json +
INSTALL-REPORT.txt) into the installed copy. The uninstaller
reads that same record and removes exactly what the installer
placed — nothing else.

Bench Press 2027 — Captain Rick's Artificial Intelligence Test,
and Computer Update System. Ricky governs the Test; the Computer
Update System keeps every driver current by the house road.

Run:  python3 install.py [target-folder]
"""

import hashlib
import json
import os
import shutil
import sys
import time

FILES = [
    "bench.py",
    "ricky.py",
    "games.py",
    "tool.py",
    "packager.py",
    "drivers.py",
    "driverstation.py",
    "learning.py",
    "selftest.py",
    "drivers-manifest.json",
    "scowl-words.txt",
    "SCOWL-COPYRIGHT.txt",
    "SDL-LICENSE.txt",
    "LICENSE.txt",
    "README.txt",
    "BENCH-RESEARCH.txt",
    "COMPONENTS.txt",
    "MERGE-RECORD.txt",
    "VERSION.txt",
    "panel/ricky-panel.html",
    "panel/captain-rick-pointing.jpg",
    "seats/terry_seat.py",
    "programs/first-watch.tool",
    # The checkers cross-check component (pydraughts, MIT — its
    # license rides along). Code only: the ballot data files are
    # not the bench's road and do not ride in the package.
    "components/pydraughts/LICENSE",
    "components/pydraughts/draughts/PDN.py",
    "components/pydraughts/draughts/__init__.py",
    "components/pydraughts/draughts/ballot_files/__init__.py",
    "components/pydraughts/draughts/ballots.py",
    "components/pydraughts/draughts/convert.py",
    "components/pydraughts/draughts/core/__init__.py",
    "components/pydraughts/draughts/core/board.py",
    "components/pydraughts/draughts/core/board_initializer.py",
    "components/pydraughts/draughts/core/board_searcher.py",
    "components/pydraughts/draughts/core/game.py",
    "components/pydraughts/draughts/core/move.py",
    "components/pydraughts/draughts/core/piece.py",
    "components/pydraughts/draughts/core/variant.py",
    "components/pydraughts/draughts/engine.py",
    "components/pydraughts/draughts/engines/__init__.py",
    "components/pydraughts/draughts/engines/checkerboard.py",
    "components/pydraughts/draughts/engines/checkerboard_extra/__init__.py",
    "components/pydraughts/draughts/engines/checkerboard_extra/engine_64.py",
    "components/pydraughts/draughts/engines/checkerboard_extra/engine_client.py",
    "components/pydraughts/draughts/engines/checkerboard_extra/engine_server.py",
    "components/pydraughts/draughts/engines/checkerboard_extra/get_checker_board.py",
    "components/pydraughts/draughts/engines/dxp.py",
    "components/pydraughts/draughts/engines/dxp_communication/__init__.py",
    "components/pydraughts/draughts/engines/dxp_communication/dxp_classes.py",
    "components/pydraughts/draughts/engines/dxp_communication/dxp_communication.py",
    "components/pydraughts/draughts/engines/hub.py",
    "components/pydraughts/draughts/svg.py",
    "components/pydraughts/draughts/tournament.py",
    "install.py",
    "uninstall.py",
    "updater.py",
    "make_update_package.py",
    "updates/index.json",
    "updates/shelf.json",
    "updates/incoming/README.txt",
    "updates/refused/README.txt",
]

HERE = os.path.dirname(os.path.abspath(__file__))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv):
    target = os.path.abspath(os.path.expanduser(
        argv[1] if len(argv) > 1 else "~/BenchPress2027"))
    if os.path.abspath(target) == HERE:
        print("That is the folder the program already stands in — "
              "nothing to install.")
        return 0
    placed = []
    for rel in FILES:
        src = os.path.join(HERE, rel)
        if not os.path.isfile(src):
            print(f"MISSING FROM PACKAGE: {rel} — the install stops; "
                  "nothing half-placed counts.")
            return 1
        dst = os.path.join(target, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        src_sha, dst_sha = sha256_file(src), sha256_file(dst)
        if src_sha != dst_sha:
            print(f"CHECKSUM MISMATCH after copy: {rel} — the "
                  "install stops.")
            return 1
        placed.append({"path": rel, "sha256": dst_sha})
    manifest = {
        "program": "bench-press-2027",
        "installed_at": time.strftime("%Y-%m-%d %H:%M UTC",
                                      time.gmtime()),
        "target": target,
        "files": placed,
    }
    with open(os.path.join(target, ".benchpress-manifest.json"),
              "w") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")
    lines = [
        "BENCH PRESS 2027 — INSTALL REPORT",
        "Captain Rick's Artificial Intelligence Test, and "
        "Computer Update System",
        f"Installed: {manifest['installed_at']}",
        f"Target: {target}",
        f"Files placed and checksum-verified: {len(placed)}",
        "",
    ]
    lines += [f"  {p['path']}  {p['sha256'][:16]}…" for p in placed]
    lines += [
        "",
        "Run the bench:      python3 bench.py --self",
        "One-button sweep:   python3 driverstation.py --self",
        "Serve the panel:    python3 ricky.py --serve 8741",
        "Remove her clean:   python3 uninstall.py",
        "Terms: BUY IT ONCE — IT'S YOURS FOR LIFE. Updates free "
        "and automatic.",
    ]
    with open(os.path.join(target, "INSTALL-REPORT.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
