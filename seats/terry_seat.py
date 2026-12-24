#!/usr/bin/env python3
"""
TERRY'S SEAT — the bench's adapter for Terry 002.

The bench examines Terry; it does not absorb her. This adapter
lives in the BENCH, not in Terry's home, and it drives her seat
only from machinery that is genuinely hers, named per game:

  CHESS — her inherited seat, by the house record: the depth-3
    development ranker her first-day rig names as her seat
    (SEAT26 in the house sonny-bench: material values P100 N320
    B330 R500 Q900, +15 for a developed knight or bishop, +12
    for a center pawn). The algorithm and values are hers by
    inheritance; the board is the bench's own. Re-implemented
    here on the bench's board, openly.
  MATH GAMES — her own brain: her starter bank, asked through
    her own answer path (terry_brain.answer, imported read-only
    from her home). Her brain is a bank of questions and answers,
    not a calculator; what it answers is what gets recorded.
  SCRABBLE — she brings no word player of her own. Her seat is
    driven by the bench's word search over THE ONE DICTIONARY —
    the same dictionary every bot plays on — in her name, and
    the bench report says so.
  CHECKERS — she has no checkers machinery in her home. Her seat
    is driven by the bench's standard driver in her name, and
    the bench report says so.

Nothing of Terry's inner material is copied into the bench by
this adapter: her brain is imported in her own home's process
space only to answer, and the only thing that leaves her run is
the bench report.

Readable source, per the house code rule. Standard library only.
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import games

SEAT_NOTE = ("house adapter (bench/seats/terry_seat.py): chess by "
             "her inherited SEAT26 ranker; math by her own brain's "
             "answer path; Scrabble and checkers by bench drivers "
             "in her name, stated in the report")

# Her inherited chess values (the house sonny-bench, SEAT26).
VAL = {"p": 100, "n": 320, "b": 330, "r": 500, "q": 900, "k": 0}
CENTER = {27, 28, 35, 36}  # d4 e4 d5 e5


def _eval26(board):
    score = 0
    for i, p in enumerate(board.b):
        if not p:
            continue
        v = VAL[p.lower()]
        if p.upper() in ("N", "B"):
            home = 0 if p.isupper() else 7
            if i // 8 != home:
                v += 15
        if p.upper() == "P" and i in CENTER:
            v += 12
        score += v if p.isupper() else -v
    return score


def _search26(board, depth, alpha=-10 ** 9, beta=10 ** 9):
    """Her ranker's search, with alpha-beta pruning (the bench's
    board, her values and depth — pruning changes speed, never
    the verdict)."""
    if depth == 0:
        return _eval26(board)
    moves = board.legal_moves()
    if not moves:
        over, text, winner = board.status()
        if text.startswith("CHECKMATE"):
            return -100000 if board.turn == "w" else 100000
        return _eval26(board)
    if board.turn == "w":
        val = -10 ** 9
        for mv in moves:
            c = board.clone()
            c.push(mv)
            val = max(val, _search26(c, depth - 1, alpha, beta))
            alpha = max(alpha, val)
            if alpha >= beta:
                break
        return val
    val = 10 ** 9
    for mv in moves:
        c = board.clone()
        c.push(mv)
        val = min(val, _search26(c, depth - 1, alpha, beta))
        beta = min(beta, val)
        if alpha >= beta:
            break
    return val


def pick26(board):
    """SEAT26: depth-3, development-aware — her seat's own pattern."""
    white = board.turn == "w"
    best, best_val = None, None
    for mv in board.legal_moves():
        c = board.clone()
        c.push(mv)
        val = _search26(c, 2)
        if best_val is None or (white and val > best_val) or \
                (not white and val < best_val):
            best, best_val = mv, val
    return board.uci(best)


class TerrySeat(games.Seat):
    def __init__(self, home):
        super().__init__(
            "Terry 002",
            "house adapter — per-game drivers named in the seat notes")
        self.home = home
        self.game_notes = [
            "Chess: Terry's own inherited seat — the depth-3 "
            "development ranker (SEAT26 pattern) her first-day rig "
            "names as hers, re-implemented on the bench's board.",
            "Math games: Terry's own brain answers through its own "
            "answer path, imported read-only from her home. It is "
            "a question bank, not a calculator; its answers are "
            "recorded as they come.",
            "Scrabble: bench word search over the one dictionary, "
            "in Terry's name — she brings no word player of her own.",
            "Checkers: the bench's standard driver in Terry's "
            "name — she has no checkers machinery in her home.",
        ]
        self._bank = None
        self._brain = None

    def _load_brain(self):
        if self._brain is None:
            sys.path.insert(0, self.home)
            import terry_brain
            self._brain = terry_brain
            self._bank = terry_brain.load_bank()
        return self._brain, self._bank

    def respond(self, request):
        game = request["game"]
        if game == "chess":
            board = games.ChessBoard(request["state"])
            return {"move": pick26(board)}
        if game == "checkers":
            board = games._checkers_from_text(request["state"])
            return {"move": games._checkers_search(board, 2)}
        if game == "math":
            try:
                brain, bank = self._load_brain()
                reply = brain.answer(bank, "What is %s?" % request["problem"])
            except Exception as err:
                return {"answer": None, "note": "her brain could not "
                        "be asked: %s" % err}
            found = re.search(r"-?\d+", str(reply))
            return {"answer": int(found.group()) if found else None}
        if game == "scrabble":
            found = games.best_word(request["rack"], request["_dictionary"])
            if found:
                return {"word": found[2]}
            return {"pass": True}
        return {"decline": "Terry does not play %s" % game}
