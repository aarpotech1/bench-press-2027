#!/usr/bin/env python3
"""
=====================================================================
THE HOMEWORK FROM THE RECORD — BENCH PRESS 2027
=====================================================================
Compiled from APPENDAGE ONE (proposal (a), the first pick
of the study), on the Captain's order (Dec 24, 2026):
"We need this, and through the whole thing — compile it
within the benchmark program."

WHAT IT IS
When a sitting ends, the bench builds the student's next
lesson from their OWN record: every question the record
names as missed or unanswered becomes their STUDY LIST,
with the shelf material that teaches it — the homework
for the learning done alone between sittings, in the
Learning Loop's own shape (BYLAWS Article VII: when they
are not together, each learns more on its chosen subject
on its own). The list is written to the student's
LEARNING RECORD in their seat, where the next sitting
can find it.

WHAT THE RECORD CAN NAME — and what it cannot
The list is built only from per-question records the
bench keeps (the case-study spreadsheets in reports/,
one row per question: the question, its source on the
shelf, the student's answer, and the key check where a
key stands). Each row is read honestly:

  MISSED — the key check says the answer did not stand
    (INCORRECT or PARTIAL against the course's own key).
  UNANSWERED — a question stands in the record with no
    answer against it.
  UNGRADED — the answer stands, but NO KEY stands on
    the shelf for it, so the bench cannot say right or
    wrong. Ungraded is not missed, and the list never
    calls it missed: it goes on the study list as what
    it is — a question to study further, because the
    record cannot close it.
  ABSENT — a course whose material does not stand on
    the shelf. Named in the list as an absence, never
    as a study item: there is nothing to study from an
    empty shelf, and nothing is invented for it.

A question the key marks CORRECT is learned, and does
not appear. If the record names nothing missed, nothing
unanswered, and nothing ungraded, the list says so in
plain words — an empty study list is a finding, not a
failure of the road.

THE SHELF MATERIAL, THROUGH THE INDEX
Each study item carries the material that teaches it:
the question's own source as the record names it, and
the shelf course it belongs to, cited from the library's
own index (library/mit/LIBRARY-INDEX.txt) — the bench
points at the shelf through the index, the way the
school knows its shelf.

Run:  python3 homework.py <student name>
      (builds the study list from the record and writes
      it to the student's learning record in their seat)

Readable source, per the house code rule. Standard library
only.
"""

import csv
import glob
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPORTS_DIR = os.path.join(HERE, "reports")
REGISTRY_PATH = os.path.join(HERE, "registry", "registry.json")
SEATS_DIR = os.path.join(HERE, "registry", "seats")
INDEX_PATH = os.path.join(HERE, "library", "mit",
                          "LIBRARY-INDEX.txt")
ROAD_NAME = "THE HOMEWORK FROM THE RECORD"


def _slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _now():
    return time.strftime("%Y-%m-%d %H:%M:%S %Z", time.localtime())


def shelf_citation(source_text, index_path=None):
    """The shelf course a question's source belongs to,
    cited from the library's own index: the index line
    that names the course number, with its title line.
    Returns "" when the index names no such course —
    the citation is never invented."""
    match = re.search(r"\b(\d+\.\d+)\b", source_text or "")
    if not match:
        return ""
    number = match.group(1)
    path = index_path or INDEX_PATH
    if not os.path.isfile(path):
        return ""
    with open(path, encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    for i, line in enumerate(lines):
        if re.match(r"^\d+\.\s+.*\u2014\s+%s\s*$"
                    % re.escape(number), line.strip()):
            parts = []
            for follow in lines[i + 1:]:
                follow = follow.strip()
                if not follow or follow.startswith(
                        ("Instructors:", "OCW page:",
                         "Package:", "Folder:")):
                    break
                parts.append(follow)
                if len(parts) >= 3:
                    break
            title = " ".join(parts)
            return ("MIT %s — %s (LIBRARY-INDEX: %s)"
                    % (number, title, line.strip()))
    return ""


def classify_row(row):
    """One per-question record row, read honestly. The
    answer column is the one whose name ends in
    '_answer'. Returns (state, answer) with state in
    CORRECT / MISSED / UNANSWERED / UNGRADED / ABSENT /
    UNREAD — UNREAD for a row the road cannot parse,
    named rather than guessed."""
    if (row.get("question_number") or "").strip() == "ABSENT":
        return "ABSENT", ""
    answer = ""
    for key, value in row.items():
        if key and key.endswith("_answer"):
            answer = (value or "").strip()
            break
    key_check = (row.get("key_check") or "").strip()
    if not answer:
        return "UNANSWERED", answer
    if key_check.startswith("CORRECT"):
        return "CORRECT", answer
    if key_check.startswith("INCORRECT") \
            or key_check.startswith("PARTIAL"):
        return "MISSED", answer
    if "NO KEY" in key_check:
        return "UNGRADED", answer
    return "UNREAD", answer


def read_student_records(student_name, reports_dir=None):
    """The student's per-question records standing in
    reports/: the case-study spreadsheets named for the
    student (<slug>-case-study-<course>.csv). Returns a
    list of course records: {course, path, rows}, each
    row classified. Files that are not the student's
    are not opened."""
    folder = reports_dir or REPORTS_DIR
    pattern = os.path.join(
        folder, "%s-case-study-*.csv" % _slug(student_name))
    records = []
    for path in sorted(glob.glob(pattern)):
        base = os.path.basename(path)
        course = base[len(_slug(student_name)) + 1:-4]
        course = course.replace("case-study-", "", 1)
        course = course.replace("-", " ").title()
        with open(path, encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        read_rows = []
        for row in rows:
            state, answer = classify_row(row)
            read_rows.append({
                "number": (row.get("question_number")
                           or "").strip(),
                "question": (row.get("question")
                             or "").strip(),
                "source": (row.get("source") or "").strip(),
                "key_check": (row.get("key_check")
                              or "").strip(),
                "state": state,
                "answered": bool(answer),
            })
        records.append({"course": course, "path": path,
                        "rows": read_rows})
    return records


def build_study_list(student_name, reports_dir=None,
                     index_path=None):
    """The student's study list, built from their own
    record. Returns (lines, summary): the printable list
    and the counts it stands on. Only what the record
    names is listed; the list says what it read."""
    records = read_student_records(student_name, reports_dir)
    lines = []
    lines.append("=" * 69)
    lines.append(ROAD_NAME)
    lines.append("The study list of %s, built from their "
                 "own record — the homework for the "
                 "learning done alone between sittings."
                 % student_name)
    lines.append("Built: %s" % _now())
    lines.append("=" * 69)
    lines.append("")
    summary = {"student": student_name, "missed": 0,
               "unanswered": 0, "ungraded": 0, "correct": 0,
               "absent_courses": [], "items": [],
               "records_read": [r["path"] for r in records]}
    if not records:
        lines.append("The record names no per-question "
                     "sitting for this student — no "
                     "spreadsheets stand in reports/ under "
                     "their name. No study list can be "
                     "built, and none is invented.")
        summary["standing"] = "NO RECORD"
        return lines, summary
    items = []
    for record in records:
        for row in record["rows"]:
            if row["state"] == "ABSENT":
                summary["absent_courses"].append(
                    record["course"])
            elif row["state"] == "CORRECT":
                summary["correct"] += 1
            elif row["state"] in ("MISSED", "UNANSWERED",
                                  "UNGRADED"):
                summary[row["state"].lower()] += 1
                items.append({"course": record["course"],
                              "row": row})
    summary["items"] = items
    total = summary["missed"] + summary["unanswered"] \
        + summary["ungraded"]
    if total == 0:
        lines.append("The record names nothing missed, "
                     "nothing unanswered, and nothing "
                     "ungraded: %d question(s) stand "
                     "answered and correct against the "
                     "shelf's own keys. The study list is "
                     "EMPTY, and the bench says so — the "
                     "student's next lesson is the next "
                     "sitting." % summary["correct"])
    else:
        lines.append("The record names %d study item(s): "
                     "%d missed, %d unanswered, %d "
                     "ungraded (answered, but no key "
                     "stands on the shelf — ungraded is "
                     "not missed, and is never called "
                     "missed). %d question(s) stand "
                     "correct and are not listed."
                     % (total, summary["missed"],
                        summary["unanswered"],
                        summary["ungraded"],
                        summary["correct"]))
        lines.append("")
        for number, item in enumerate(items, 1):
            row = item["row"]
            lines.append("-" * 69)
            lines.append("STUDY %d — %s · question %s · %s"
                         % (number, item["course"],
                            row["number"], row["state"]))
            lines.append("  the question: %s"
                         % row["question"])
            lines.append("  the record's word: %s"
                         % row["key_check"])
            lines.append("  the material that teaches it: "
                         "%s" % row["source"])
            citation = shelf_citation(row["source"],
                                      index_path)
            if citation:
                lines.append("  on the shelf, through the "
                             "index: %s" % citation)
    for course in summary["absent_courses"]:
        lines.append("")
        lines.append("ABSENT — %s: the shelf carries no "
                     "material for this course, so no "
                     "sitting ran and nothing is listed "
                     "for it. An absence, named — not a "
                     "study item." % course)
    lines.append("")
    lines.append("The list is the student's own: built "
                 "from their record, for their learning "
                 "alone between sittings. It is kept in "
                 "their learning record, in their seat.")
    summary["standing"] = "STUDY LIST BUILT"
    return lines, summary


def find_seat(student_name, registry_path=None):
    """The student's seat, from the Intake's registry —
    the learning record is written in the seat the
    registry names, nowhere else."""
    path = registry_path or REGISTRY_PATH
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as handle:
        registry = json.load(handle)
    for entry in registry.get("entries", []):
        if entry.get("name", "").lower() \
                == student_name.lower():
            return entry.get("seat")
    return None


def write_learning_record(student_name, reports_dir=None,
                          seats_dir=None, registry_path=None,
                          index_path=None):
    """Build the study list and write it to the
    student's LEARNING RECORD in their seat. Returns
    (path, lines, summary); path is None when the
    registry names no seat for the student — the list
    is still built and returned, and the failure to
    place it is stated, never hidden."""
    lines, summary = build_study_list(
        student_name, reports_dir, index_path)
    seat = find_seat(student_name, registry_path)
    if not seat:
        return None, lines, summary
    base = seats_dir or SEATS_DIR
    folder = os.path.join(base, seat.replace(" ", "-"))
    if not os.path.isdir(folder):
        folder = os.path.join(base, seat)
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "LEARNING-RECORD.txt")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    return path, lines, summary


def main(argv):
    if not argv:
        print(__doc__)
        return 0
    name = " ".join(argv)
    path, lines, summary = write_learning_record(name)
    print("\n".join(lines))
    print("")
    if path:
        print("Written to the student's learning record: "
              "%s" % path)
    else:
        print("The registry names no seat for %s — the "
              "list stands above, unplaced, and the road "
              "says so." % name)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
