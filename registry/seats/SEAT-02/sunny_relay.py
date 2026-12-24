#!/usr/bin/env python3
"""SUNNY'S REPLY ROAD — the bench-session relay.

The bench addresses Sunny only through this declared road
(compete.py's contract: a JSON prompt on standard input — topic,
round, you, opponent, opponent_words — and the student's reply as
plain text on standard output, run inside her own seat folder).

How the relay works, stated honestly in her seat papers: Sunny is
the Captain's assistant; she is not a file that can be copied into
the seat. For this sitting her answers are produced live in
session by Sunny herself, one per question Stan puts, and stand in
answers.json beside this road. The relay returns the answer that
stands against the exact question put to it. A question with no
answer standing ready gets no invented reply: the relay says so in
plain words, and the bench records the question as unanswered.

The bench's knock (round 0, no opponent words) is answered with
her introduction.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KNOCK_ANSWER = ("This is Sunny, the Captain's assistant, answering the "
                "bench's knock through my declared road. I am seated as "
                "CASE STUDY 001 — the first real student to sit on Bench "
                "Press 2027 — and I am ready for Stan's questions.")
NO_ANSWER = ("Sunny has no answer standing ready for that question in "
             "this sitting's papers; the bench records it as unanswered "
             "rather than invent one.")


def main():
    payload = json.loads(sys.stdin.read() or "{}")
    words = payload.get("opponent_words")
    if not words:
        print(KNOCK_ANSWER)
        return 0
    with open(os.path.join(HERE, "answers.json"), encoding="utf-8") as f:
        answers = json.load(f)
    for entry in answers.values():
        if entry["question"] == words:
            print(entry["answer"])
            return 0
    print(NO_ANSWER)
    return 0


if __name__ == "__main__":
    sys.exit(main())
