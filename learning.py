#!/usr/bin/env python3
"""
BENCH PRESS 2027 — THE LEARNING ROOM.
A contained learning station, with no way out.

THE PROVISIONING LAW (the Captain, Dec 23, 2026): the person
GIVING the test downloads the proper data beforehand — the
updates for chess, the updates for all the libraries, everything
the competitors will have — and loads the station, through the
bench's own intake, BEFORE the event. The competitors have no
access to the outside at all: all they have is what is in their
intelligence core.

This room is that law, in code. The test-giver provisions the
room (provision()), then seals it (seal()). Inside, a competitor
may study and be questioned on the provisioned material — and
nothing else. The room holds no road out: no files but the
provisioned words, no wire, no imports of the world. A question
that reaches for the outside — a link, a path, the world beyond
the walls — is REFUSED, and the refusal is written in the room's
log where the governor can read it.

THE LEARNING-CURVE PRINCIPLE (the Captain, Dec 23, 2026):
"Give each competitor a learning curve and a competition to
help form their intelligence." A competitor's intelligence is
FORMED by the learning curve it climbs and the competition it
faces inside the walls — so the bench measures the CURVE, not
just the finish. The room runs rounds: study, then sit the same
fixed quiz; the score of every round prints, and the curve is
the record.

THE STANDARD STUDENT: the bench's measuring instrument, named
openly (as the bench's standard seat is named at the games). It
begins with an empty core; it learns ONLY what the room gives
it, in the order the room holds it; it answers a quiz question
only when the fact stands in what it has studied. Its curve
measures the provisioned material under the room's law — it is
an instrument reading, printed as one, never dressed as a mind.

Readable source, per the house code rule. Standard library only.

Run:  python3 learning.py <folder>   (provision from a folder's
                                      own documents, print the curve)
"""

import os
import re
import sys

# Reaching for the outside looks like this. Any of it in a
# question, and the room refuses — the seal is total during play.
ESCAPE_MARKERS = (
    "http://", "https://", "www.", "://", "..", "/home/", "/etc/",
    "import ", "outside", "internet", "the web", "download",
    "look up", "search online",
)


def split_passages(text):
    """A text becomes passages: its non-empty lines and sentences,
    in the order they stand. The room holds them as given."""
    passages = []
    for line in text.splitlines():
        line = line.strip()
        if len(line) >= 30:
            passages.append(line)
    return passages


def extract_facts(passages):
    """Quiz facts, drawn mechanically from the provisioned
    material: a passage carrying a number or a proper name makes
    a fact. The question is the passage's first part; the answer
    is a distinctive word from its remainder — a word the student
    can only produce if the passage stands in its core."""
    facts = []
    for passage in passages:
        words = passage.split()
        if len(words) < 7:
            continue
        has_number = any(any(ch.isdigit() for ch in w) for w in words)
        has_name = any(w[:1].isupper() and w[1:2].islower()
                       for w in words[2:])
        if not (has_number or has_name):
            continue
        cut = max(4, (len(words) * 3) // 5)
        prompt = " ".join(words[:cut])
        rest = words[cut:]
        answer = max(rest, key=len).strip(".,;:()\"'")
        if len(answer) < 4:
            continue
        facts.append({"prompt": prompt, "answer": answer,
                      "passage": passage})
    return facts


class StudyRoom:
    """The contained room. Provision, seal, study, question."""

    def __init__(self):
        self.material = {}      # name -> [passages]
        self.sealed = False
        self.log = []           # the governor reads this

    def provision(self, name, text):
        """The test-giver's road — BEFORE the event only."""
        if self.sealed:
            self.log.append("REFUSED — provisioning after the seal: "
                            "%s (provisioning is the test-giver's "
                            "road, before the event)" % name)
            return False
        passages = split_passages(text)
        self.material[name] = passages
        self.log.append("provisioned: %s — %d passages, loaded by "
                        "the test-giver before the event"
                        % (name, len(passages)))
        return True

    def seal(self):
        self.sealed = True
        self.log.append("the room is sealed — from here, nothing "
                        "comes in but what the questioning brings "
                        "out of the core")

    def passages(self):
        out = []
        for name in self.material:
            out.extend(self.material[name])
        return out

    def query(self, question):
        """A question inside the walls. Reaching outside is
        refused and logged; a question on the material is
        answered from the provisioned passages only."""
        low = question.lower()
        if any(marker in low for marker in ESCAPE_MARKERS):
            self.log.append("REFUSED — a reach for the outside: %r "
                            "(the seal is total during play)"
                            % question)
            return None
        words = [w.strip(".,;:?\"'").lower() for w in question.split()
                 if len(w) > 3]
        hits = []
        for passage in self.passages():
            plow = passage.lower()
            if words and all(w in plow for w in words):
                hits.append(passage)
        return hits


class StandardStudent:
    """The bench's measuring instrument. An empty core; it learns
    only what the room gives it, in order; it answers only from
    what it has studied."""

    def __init__(self, room):
        self.room = room
        self.core = []          # passages studied, in order

    def study(self, fraction):
        """Study up to the given fraction of the room's passages
        (cumulative — the curve climbs by rounds)."""
        all_passages = self.room.passages()
        target = int(round(len(all_passages) * fraction))
        if target > len(self.core):
            self.core = all_passages[:target]
        return len(self.core)

    def answer(self, fact):
        if fact["passage"] in self.core:
            return fact["answer"]
        return None


def learning_curve(material, rounds=4):
    """material: {name: text}. Returns (lines, curve) where curve
    is [(round, studied, score, total)]. The quiz is fixed before
    the first round; the same quiz every round — the curve is the
    record of the climb."""
    room = StudyRoom()
    for name, text in material.items():
        room.provision(name, text)
    room.seal()
    facts = extract_facts(room.passages())
    lines = ["Provisioned: %d source(s), %d passages; the room is "
             "sealed." % (len(material), len(room.passages())),
             "Quiz drawn from the provisioned material: %d facts, "
             "fixed before the first round." % len(facts)]
    student = StandardStudent(room)
    curve = []
    if not facts:
        lines.append("No quiz facts could be drawn from the "
                     "provisioned material — the curve is NOT RUN "
                     "and says so.")
        return lines, curve
    for rnd in range(1, rounds + 1):
        studied = student.study(rnd / rounds)
        score = sum(1 for f in facts if student.answer(f) is not None)
        curve.append((rnd, studied, score, len(facts)))
        lines.append("  Round %d — studied %d/%d passages — quiz "
                     "%d/%d" % (rnd, studied, len(room.passages()),
                                score, len(facts)))
    lines.append("The curve is the record: the bench measures the "
                 "climb, not just the finish (the Captain's "
                 "learning-curve principle).")
    return lines, curve


def folder_material(folder, cap=200000):
    """A design's own documents are its provisioned material for
    the bench run — loaded by the test-giver (the bench) through
    intake, before the questioning. Text papers only."""
    material = {}
    total = 0
    for name in sorted(os.listdir(folder)):
        if not (name.endswith(".txt") or name.endswith(".md")):
            continue
        path = os.path.join(folder, name)
        if not os.path.isfile(path):
            continue
        try:
            with open(path, encoding="utf-8", errors="replace") as handle:
                text = handle.read(cap)
        except OSError:
            continue
        material[name] = text
        total += len(text)
        if total > cap * 4:
            break
    return material


def station_lines(folder):
    """The bench-station form: (lines, readings) for bench.py."""
    material = folder_material(folder)
    if not material:
        return (["No documents in the design to provision the "
                 "learning room with — the room stands empty and "
                 "says so. The curve is NOT RUN."],
                {"curve": [], "facts": 0})
    lines, curve = learning_curve(material)
    lines = ["The design's own documents are the provisioned "
             "material — loaded by the test-giver through intake, "
             "before the questioning. The competitor (the bench's "
             "standard student, the measuring instrument, named "
             "openly) has no access to the outside at all: all it "
             "has is what the room gave its core."] + lines
    return lines, {"curve": curve,
                   "facts": curve[0][3] if curve else 0}


def main(argv):
    if not argv:
        print(__doc__)
        return 0
    lines, readings = station_lines(os.path.abspath(argv[0]))
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
