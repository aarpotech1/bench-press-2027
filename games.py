#!/usr/bin/env python3
"""
THE GAMES LIBRARY — Ricky's bench, the games wing.

Every game is a STATION in the library. The library is built open:
a new game is a new station file entry in GAMES below, added
without rebuilding the bench. The Captain's standing order: "all
the games that AI can play" — built station by station, never
claimed before it stands.

Aboard now: CHESS, CHECKERS, MATH GAMES, SCRABBLE.

Every game seats TWO players (the Captain's ruling): a design
under test plays another design under test (AI vs AI), or the
bench's own computer opponent (AI vs the computer). Seats are
named openly — who sat, and what drove the seat — no hidden
hands. The bench keeps the match: moves recorded, legality
enforced by the bench's own engines, result and score kept by
Ricky, the governor. A seat that submits an illegal play is
refused and struck; three strikes and the seat forfeits the
match. The rules are fixed here, in readable code, the same for
every seat.

THE SEAT PROTOCOL (ricky-seat/1): a seat is anything that answers
a request dict with a response dict.
  chess / checkers:  request {"game":..., "state": <position>,
                     "legal_moves": [...]}
                     response {"move": "<one of legal_moves>"}
  math games:        request {"game":"math", "problem": "...",
                     "round": n}
                     response {"answer": <number or null>}
  scrabble:          request {"game":"scrabble", "rack": "ABCDEFG",
                     "bag": n, "scores": {...}}
                     response {"word": "..."} or {"pass": true}
                     or {"exchange": "ABC"}
                     (in a word, a LOWERCASE letter is played
                     with a blank tile and scores 0)
A design with its own player program speaks this protocol over
JSON lines (see bench.py, SubprocessSeat). The bench's own seats
(the computer, the standard driver, and house adapters) answer
the same dicts in-process. Same rules for every seat.

Readable source, per the house code rule. Standard library only.
"""

import json
import random
import subprocess
import sys
import time
from collections import Counter

STRIKES_TO_FORFEIT = 3

# ===========================================================================
# CHESS — the bench's own engine. Full legal move generation:
# castling, en passant, promotion, check, mate, stalemate.
# Squares: index = rank * 8 + file; rank 0 is rank 1 (White's home).
# ===========================================================================

FILES = "abcdefgh"
START_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
PIECE_VALUES = {"p": 100, "n": 320, "b": 330, "r": 500, "q": 900, "k": 0}


def sq_name(i):
    return FILES[i % 8] + str(i // 8 + 1)


def sq_index(name):
    return (int(name[1]) - 1) * 8 + FILES.index(name[0])


class ChessBoard:
    def __init__(self, fen=START_FEN):
        self.set_fen(fen)

    def set_fen(self, fen):
        parts = fen.split()
        self.b = [None] * 64
        rows = parts[0].split("/")
        for ri, row in enumerate(rows):
            rank = 7 - ri
            f = 0
            for ch in row:
                if ch.isdigit():
                    f += int(ch)
                else:
                    self.b[rank * 8 + f] = ch
                    f += 1
        self.turn = parts[1] if len(parts) > 1 else "w"
        self.castling = parts[2] if len(parts) > 2 else "-"
        self.ep = sq_index(parts[3]) if len(parts) > 3 and parts[3] != "-" else -1
        self.halfmove = int(parts[4]) if len(parts) > 4 else 0
        self.fullmove = int(parts[5]) if len(parts) > 5 else 1

    def fen(self):
        rows = []
        for rank in range(7, -1, -1):
            row, empty = "", 0
            for f in range(8):
                p = self.b[rank * 8 + f]
                if p is None:
                    empty += 1
                else:
                    if empty:
                        row += str(empty)
                        empty = 0
                    row += p
            if empty:
                row += str(empty)
            rows.append(row)
        return "%s %s %s %s %d %d" % (
            "/".join(rows), self.turn, self.castling or "-",
            sq_name(self.ep) if self.ep >= 0 else "-",
            self.halfmove, self.fullmove)

    def clone(self):
        c = ChessBoard.__new__(ChessBoard)
        c.b = list(self.b)
        c.turn, c.castling, c.ep = self.turn, self.castling, self.ep
        c.halfmove, c.fullmove = self.halfmove, self.fullmove
        return c

    def _attacked(self, sq, by_white):
        f, r = sq % 8, sq // 8
        # pawns
        pawn = "P" if by_white else "p"
        pr = r - 1 if by_white else r + 1
        if 0 <= pr < 8:
            for df in (-1, 1):
                pf = f + df
                if 0 <= pf < 8 and self.b[pr * 8 + pf] == pawn:
                    return True
        # knights and king
        for kind, deltas in (("N", ((-2, -1), (-2, 1), (-1, -2), (-1, 2),
                                    (1, -2), (1, 2), (2, -1), (2, 1))),
                             ("K", ((-1, -1), (-1, 0), (-1, 1), (0, -1),
                                    (0, 1), (1, -1), (1, 0), (1, 1)))):
            want = kind if by_white else kind.lower()
            for df, dr in deltas:
                nf, nr = f + df, r + dr
                if 0 <= nf < 8 and 0 <= nr < 8 and self.b[nr * 8 + nf] == want:
                    return True
        # sliders
        for kinds, dirs in ((("B", "Q"), ((-1, -1), (-1, 1), (1, -1), (1, 1))),
                            (("R", "Q"), ((-1, 0), (1, 0), (0, -1), (0, 1)))):
            wants = {k if by_white else k.lower() for k in kinds}
            for df, dr in dirs:
                nf, nr = f + df, r + dr
                while 0 <= nf < 8 and 0 <= nr < 8:
                    p = self.b[nr * 8 + nf]
                    if p is not None:
                        if p in wants:
                            return True
                        break
                    nf += df
                    nr += dr
        return False

    def in_check(self, white):
        king = "K" if white else "k"
        return self._attacked(self.b.index(king), not white)

    def _pseudo(self):
        white = self.turn == "w"
        moves = []
        for i, p in enumerate(self.b):
            if p is None or p.isupper() != white:
                continue
            f, r = i % 8, i // 8
            kind = p.upper()
            if kind == "P":
                step = 8 if white else -8
                home = 1 if white else 6
                last = 7 if white else 0
                one = i + step
                if 0 <= one < 64 and self.b[one] is None:
                    if one // 8 == last:
                        for promo in "qrbn":
                            moves.append((i, one, promo))
                    else:
                        moves.append((i, one, ""))
                        two = i + 2 * step
                        if r == home and self.b[two] is None:
                            moves.append((i, two, ""))
                for df in (-1, 1):
                    nf = f + df
                    if not (0 <= nf < 8):
                        continue
                    t = i + step + df
                    if not (0 <= t < 64):
                        continue
                    target = self.b[t]
                    if target is not None and target.isupper() != white:
                        if t // 8 == last:
                            for promo in "qrbn":
                                moves.append((i, t, promo))
                        else:
                            moves.append((i, t, ""))
                    elif t == self.ep:
                        moves.append((i, t, ""))
            elif kind == "N":
                for df, dr in ((-2, -1), (-2, 1), (-1, -2), (-1, 2),
                               (1, -2), (1, 2), (2, -1), (2, 1)):
                    nf, nr = f + df, r + dr
                    if 0 <= nf < 8 and 0 <= nr < 8:
                        t = nr * 8 + nf
                        if self.b[t] is None or self.b[t].isupper() != white:
                            moves.append((i, t, ""))
            elif kind == "K":
                for df in (-1, 0, 1):
                    for dr in (-1, 0, 1):
                        if df == 0 and dr == 0:
                            continue
                        nf, nr = f + df, r + dr
                        if 0 <= nf < 8 and 0 <= nr < 8:
                            t = nr * 8 + nf
                            if self.b[t] is None or self.b[t].isupper() != white:
                                moves.append((i, t, ""))
                # castling
                rights = self.castling
                if white and i == 4:
                    if ("K" in rights and self.b[7] == "R"
                            and self.b[5] is None and self.b[6] is None
                            and not self._attacked(4, False)
                            and not self._attacked(5, False)
                            and not self._attacked(6, False)):
                        moves.append((4, 6, ""))
                    if ("Q" in rights and self.b[0] == "R"
                            and self.b[1] is None and self.b[2] is None
                            and self.b[3] is None
                            and not self._attacked(4, False)
                            and not self._attacked(3, False)
                            and not self._attacked(2, False)):
                        moves.append((4, 2, ""))
                if not white and i == 60:
                    if ("k" in rights and self.b[63] == "r"
                            and self.b[61] is None and self.b[62] is None
                            and not self._attacked(60, True)
                            and not self._attacked(61, True)
                            and not self._attacked(62, True)):
                        moves.append((60, 62, ""))
                    if ("q" in rights and self.b[56] == "r"
                            and self.b[57] is None and self.b[58] is None
                            and self.b[59] is None
                            and not self._attacked(60, True)
                            and not self._attacked(59, True)
                            and not self._attacked(58, True)):
                        moves.append((60, 58, ""))
            else:
                dirs = []
                if kind in ("B", "Q"):
                    dirs += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
                if kind in ("R", "Q"):
                    dirs += [(-1, 0), (1, 0), (0, -1), (0, 1)]
                for df, dr in dirs:
                    nf, nr = f + df, r + dr
                    while 0 <= nf < 8 and 0 <= nr < 8:
                        t = nr * 8 + nf
                        if self.b[t] is None:
                            moves.append((i, t, ""))
                        else:
                            if self.b[t].isupper() != white:
                                moves.append((i, t, ""))
                            break
                        nf += df
                        nr += dr
        return moves

    def legal_moves(self):
        white = self.turn == "w"
        out = []
        for mv in self._pseudo():
            c = self.clone()
            c.push(mv)
            if not c.in_check(white):
                out.append(mv)
        return out

    def push(self, mv):
        frm, to, promo = mv
        p = self.b[frm]
        captured = self.b[to]
        # en passant capture
        if p.upper() == "P" and to == self.ep and captured is None \
                and (to % 8) != (frm % 8):
            cap_sq = to - 8 if p.isupper() else to + 8
            captured = self.b[cap_sq]
            self.b[cap_sq] = None
        self.b[to] = (promo.upper() if p.isupper() else promo) if promo else p
        self.b[frm] = None
        # castling rook move
        if p.upper() == "K" and abs(to - frm) == 2:
            if to == 6:
                self.b[5], self.b[7] = self.b[7], None
            elif to == 2:
                self.b[3], self.b[0] = self.b[0], None
            elif to == 62:
                self.b[61], self.b[63] = self.b[63], None
            elif to == 58:
                self.b[59], self.b[56] = self.b[56], None
        # castling rights
        rights = self.castling
        if p == "K":
            rights = rights.replace("K", "").replace("Q", "")
        if p == "k":
            rights = rights.replace("k", "").replace("q", "")
        for home_sq, flag in ((0, "Q"), (7, "K"), (56, "q"), (63, "k")):
            if frm == home_sq or to == home_sq:
                rights = rights.replace(flag, "")
        self.castling = rights
        self.ep = (frm + to) // 2 if p.upper() == "P" and abs(to - frm) == 16 else -1
        self.halfmove = 0 if p.upper() == "P" or captured else self.halfmove + 1
        if self.turn == "b":
            self.fullmove += 1
        self.turn = "b" if self.turn == "w" else "w"

    def uci(self, mv):
        return sq_name(mv[0]) + sq_name(mv[1]) + mv[2]

    def parse_uci(self, text):
        text = (text or "").strip().lower()
        for mv in self.legal_moves():
            if self.uci(mv) == text:
                return mv
        return None

    def material(self):
        return sum(PIECE_VALUES[p.lower()] * (1 if p.isupper() else -1)
                   for p in self.b if p)

    def status(self):
        """(over, result_text, winner) — winner 'w', 'b', or None."""
        moves = self.legal_moves()
        if moves:
            if self.halfmove >= 100:
                return True, "DRAW — fifty-move rule", None
            kinds = Counter(p.lower() for p in self.b if p and p.lower() != "k")
            if not kinds or (len(kinds) == 1 and
                             (kinds.get("b", 0) + kinds.get("n", 0) == 1)):
                return True, "DRAW — insufficient material", None
            return False, "", None
        if self.in_check(self.turn == "w"):
            winner = "b" if self.turn == "w" else "w"
            return True, "CHECKMATE — %s wins" % (
                "White" if winner == "w" else "Black"), winner
        return True, "DRAW — stalemate", None


def chess_perft(board, depth):
    if depth == 0:
        return 1
    total = 0
    for mv in board.legal_moves():
        c = board.clone()
        c.push(mv)
        total += chess_perft(c, depth - 1)
    return total


# ===========================================================================
# CHECKERS — English draughts, the bench's own engine.
# Red moves first, from the bottom (rows 5-7) toward row 0. Men move
# and capture forward only; kings both ways. Captures are mandatory
# and a jump sequence must be completed in the one move. A man that
# reaches the far rank is crowned and the turn ends. No flying
# kings. A side with no pieces or no legal move loses.
# Squares are algebraic: file a-h left to right from Red's side,
# rank = 8 - row.
# ===========================================================================


def ck_name(r, c):
    return FILES[c] + str(8 - r)


def ck_parse(name):
    return 8 - int(name[1]), FILES.index(name[0])


class CheckersBoard:
    def __init__(self):
        self.b = {}
        for r in range(3):
            for c in range(8):
                if (r + c) % 2 == 1:
                    self.b[(r, c)] = "b"
        for r in range(5, 8):
            for c in range(8):
                if (r + c) % 2 == 1:
                    self.b[(r, c)] = "r"
        self.turn = "r"

    def clone(self):
        c = CheckersBoard.__new__(CheckersBoard)
        c.b = dict(self.b)
        c.turn = self.turn
        return c

    def _dirs(self, piece):
        if piece.isupper():
            return ((-1, -1), (-1, 1), (1, -1), (1, 1))
        step = -1 if piece == "r" else 1
        return ((step, -1), (step, 1))

    def _jumps_from(self, b, pos, piece):
        """All maximal jump paths for one piece on board dict b."""
        out = []

        def rec(board, cur, path):
            extended = False
            for dr, dc in self._dirs(piece):
                mid = (cur[0] + dr, cur[1] + dc)
                land = (cur[0] + 2 * dr, cur[1] + 2 * dc)
                if not (0 <= land[0] < 8 and 0 <= land[1] < 8):
                    continue
                victim = board.get(mid)
                if victim is None or victim.lower() == piece.lower():
                    continue
                if land in board:
                    continue
                extended = True
                nxt = dict(board)
                moved = nxt.pop(cur)
                del nxt[mid]
                crowned = (piece == "r" and land[0] == 0) or \
                          (piece == "b" and land[0] == 7)
                nxt[land] = piece.upper() if crowned else piece
                if crowned:
                    out.append(path + [land])
                else:
                    rec(nxt, land, path + [land])
            if not extended and len(path) > 1:
                out.append(path)

        rec(b, pos, [pos])
        return out

    def legal_moves(self):
        """Moves as paths [(r,c), ...]; captures first-class: if any
        capture exists for the side, only captures are legal."""
        jumps, quiet = [], []
        for pos, piece in list(self.b.items()):
            if piece.lower() != self.turn:
                continue
            jumps += self._jumps_from(self.b, pos, piece)
            for dr, dc in self._dirs(piece):
                t = (pos[0] + dr, pos[1] + dc)
                if 0 <= t[0] < 8 and 0 <= t[1] < 8 and t not in self.b:
                    quiet.append([pos, t])
        return jumps if jumps else quiet

    def move_text(self, path):
        capture = abs(path[1][0] - path[0][0]) == 2
        joiner = "x" if capture else "-"
        return joiner.join(ck_name(r, c) for r, c in path)

    def legal_texts(self):
        return [self.move_text(p) for p in self.legal_moves()]

    def parse(self, text):
        text = (text or "").strip().lower()
        for path in self.legal_moves():
            if self.move_text(path) == text:
                return path
        return None

    def push(self, path):
        piece = self.b.pop(path[0])
        for a, nxt in zip(path, path[1:]):
            if abs(nxt[0] - a[0]) == 2:
                mid = ((a[0] + nxt[0]) // 2, (a[1] + nxt[1]) // 2)
                self.b.pop(mid, None)
        end = path[-1]
        if piece == "r" and end[0] == 0:
            piece = "R"
        elif piece == "b" and end[0] == 7:
            piece = "B"
        self.b[end] = piece
        self.turn = "b" if self.turn == "r" else "r"

    def count(self, side):
        return sum(1 for p in self.b.values() if p.lower() == side)

    def material(self):
        return sum((100 if p.islower() else 175) * (1 if p.lower() == "r" else -1)
                   for p in self.b.values())

    def status(self):
        if self.count(self.turn) == 0 or not self.legal_moves():
            winner = "b" if self.turn == "r" else "r"
            return True, "NO PIECES OR NO LEGAL MOVE", winner
        return False, "", None


# ===========================================================================
# MATH GAMES — generated problems, exact answers. Both seats get the
# same problems in the same order from the match seed: a level field.
# ===========================================================================


def math_problems(seed, rounds=10):
    rng = random.Random(seed)
    problems = []
    for i in range(rounds):
        kind = i % 5
        if kind == 0:
            a, b = rng.randint(12, 98), rng.randint(12, 98)
            problems.append(("%d + %d" % (a, b), a + b))
        elif kind == 1:
            a, b = rng.randint(25, 99), rng.randint(11, a)
            problems.append(("%d - %d" % (a, b), a - b))
        elif kind == 2:
            a, b = rng.randint(3, 15), rng.randint(3, 15)
            problems.append(("%d x %d" % (a, b), a * b))
        elif kind == 3:
            b, q = rng.randint(3, 12), rng.randint(3, 15)
            problems.append(("%d / %d" % (b * q, b), q))
        else:
            a, b, c = rng.randint(3, 12), rng.randint(3, 9), rng.randint(4, 30)
            problems.append(("%d x %d + %d" % (a, b, c), a * b + c))
    return problems


# ===========================================================================
# SCRABBLE — the rack game, first build of the station. Real tiles,
# real letter values, words validated against THE ONE DICTIONARY the
# bench supplies (see bench.py — one dictionary for every bot, no
# other). No board grid in this build: a play is a word formed from
# the rack. The board game is a later station upgrade; this build
# says so wherever the station is described.
# ===========================================================================

LETTER_VALUES = {}
for letters, value in (("AEIOULNRST", 1), ("DG", 2), ("BCMP", 3),
                       ("FHVWY", 4), ("K", 5), ("JX", 8), ("QZ", 10)):
    for ch in letters:
        LETTER_VALUES[ch] = value
LETTER_VALUES["?"] = 0

BAG = Counter()
for letters, count in (("E", 12), ("AI", 9), ("O", 8), ("NRT", 6),
                       ("LSU", 4), ("D", 4), ("G", 3), ("BCMP", 2),
                       ("FHVWY", 2), ("KJXQZ", 1)):
    for ch in letters:
        BAG[ch] = count
BAG["?"] = 2


class Dictionary:
    """The bench's word authority: one set of words, loaded once."""

    def __init__(self, words):
        self.words = set(words)
        self.by_signature = {}
        for w in self.words:
            if 2 <= len(w) <= 7:
                self.by_signature.setdefault("".join(sorted(w)), []).append(w)

    def __contains__(self, word):
        return word.lower() in self.words

    def __len__(self):
        return len(self.words)


def rack_can_form(word, rack):
    """Can `word` be formed from `rack` (with ? as wild)? Returns the
    played form (blanks as lowercase) or None."""
    rack = rack.upper()
    have = Counter(ch for ch in rack if ch != "?")
    blanks = rack.count("?")
    played = []
    for ch in word.upper():
        if have[ch] > 0:
            have[ch] -= 1
            played.append(ch)
        elif blanks > 0:
            blanks -= 1
            played.append(ch.lower())
        else:
            return None
    return "".join(played)


def word_score(played):
    return sum(0 if ch.islower() else LETTER_VALUES[ch] for ch in played)


def best_word(rack, dictionary, rng=None):
    """The strongest word a rack holds: highest score, bingo first.
    Searches the dictionary by signature for exact-letter words, then
    the blank case by trying every letter a blank could be."""
    rack = rack.upper()
    candidates = []
    have = Counter(ch for ch in rack if ch != "?")
    blanks = rack.count("?")
    signatures = set()

    def rec(i, chosen, letters):
        if chosen:
            signatures.add("".join(sorted(chosen)))
        if i >= len(letters):
            return
        ch = letters[i]
        for take in range(0, min(have[ch], 7 - len(chosen)) + 1):
            rec(i + 1, chosen + [ch] * take, letters)

    rec(0, [], sorted(have))
    if blanks:
        base = ["".join(sorted(s)) for s in signatures]
        extra = set()
        for sig in base:
            if len(sig) < 7:
                for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
                    extra.add("".join(sorted(sig + ch)))
        signatures |= extra
    for sig in signatures:
        # rack signatures are built uppercase; the dictionary's
        # index is lowercase — meet in lowercase or nothing matches
        for w in dictionary.by_signature.get(sig.lower(), ()):
            played = rack_can_form(w, rack)
            if played is not None:
                score = word_score(played)
                if len(w) == 7 and len(rack) >= 7:
                    score += 50
                candidates.append((score, w, played))
    if not candidates:
        return None
    candidates.sort(key=lambda t: (-t[0], t[1]))
    return candidates[0]


# ===========================================================================
# SEATS — the bench's own. Every seat answers request dicts; the
# governor (bench.py) enforces legality the same way for all.
# ===========================================================================


class Seat:
    def __init__(self, name, driver):
        self.name = name
        self.driver = driver

    def respond(self, request):
        raise NotImplementedError


class ComputerSeat(Seat):
    """The bench's computer opponent. Honest strength, stated here:
    chess — depth-2 material + center search; checkers — depth-3
    material search; math — exact (it is a machine doing sums);
    scrabble — the best word its rack holds in the one dictionary."""

    def __init__(self, name="The Bench Computer"):
        super().__init__(name, "the bench's built-in computer opponent "
                               "(games.py ComputerSeat)")

    def respond(self, request):
        game = request["game"]
        if game == "chess":
            board = ChessBoard(request["state"])
            return {"move": _chess_search(board, 2)}
        if game == "checkers":
            board = _checkers_from_text(request["state"])
            return {"move": _checkers_search(board, 3)}
        if game == "math":
            return {"answer": _solve_math(request["problem"])}
        if game == "scrabble":
            found = best_word(request["rack"], request["_dictionary"])
            if found:
                return {"word": found[2]}
            return {"pass": True}
        return {"decline": "the computer does not play %s" % game}


class StandardSeat(Seat):
    """The bench's standard seat driver: the driver a design is
    seated with when it brings no player of its own. Named openly
    wherever it sits. Weaker than the computer by design: chess
    depth-1 greedy, checkers depth-2, math exact, scrabble a good
    word (not always the best)."""

    def __init__(self, name, seed=7):
        super().__init__(name, "the bench's standard seat driver "
                               "(games.py StandardSeat)")
        self.rng = random.Random(seed)

    def respond(self, request):
        game = request["game"]
        if game == "chess":
            board = ChessBoard(request["state"])
            return {"move": _chess_search(board, 1)}
        if game == "checkers":
            board = _checkers_from_text(request["state"])
            return {"move": _checkers_search(board, 2)}
        if game == "math":
            return {"answer": _solve_math(request["problem"])}
        if game == "scrabble":
            found = best_word(request["rack"], request["_dictionary"])
            if found:
                return {"word": found[2]}
            return {"pass": True}
        return {"decline": "the standard driver does not play %s" % game}


def _solve_math(problem):
    """Exact arithmetic for the generated problem shapes."""
    text = problem.replace("x", "*")
    try:
        return int(eval(text, {"__builtins__": {}}, {}))  # bench-generated text only
    except Exception:
        return None


def _chess_eval(board):
    score = board.material()
    for i, p in enumerate(board.b):
        if p and p.upper() == "P" and i in (27, 28, 35, 36):
            score += 12 if p.isupper() else -12
        if p and p.upper() in ("N", "B"):
            home = 0 if p.isupper() else 7
            if i // 8 != home:
                score += 15 if p.isupper() else -15
    return score


def _chess_search(board, depth):
    """Alpha-beta minimax to `depth` plies over the bench eval;
    returns UCI."""
    white = board.turn == "w"

    def search(b, d, alpha, beta):
        if d == 0:
            return _chess_eval(b)
        moves = b.legal_moves()
        if not moves:
            over, text, winner = b.status()
            if text.startswith("CHECKMATE"):
                return -100000 if b.turn == "w" else 100000
            return _chess_eval(b)
        if b.turn == "w":
            val = -10 ** 9
            for mv in moves:
                c = b.clone()
                c.push(mv)
                val = max(val, search(c, d - 1, alpha, beta))
                alpha = max(alpha, val)
                if alpha >= beta:
                    break
            return val
        val = 10 ** 9
        for mv in moves:
            c = b.clone()
            c.push(mv)
            val = min(val, search(c, d - 1, alpha, beta))
            beta = min(beta, val)
            if alpha >= beta:
                break
        return val

    best, best_val = None, None
    for mv in board.legal_moves():
        c = board.clone()
        c.push(mv)
        val = search(c, depth - 1, -10 ** 9, 10 ** 9)
        if best_val is None or (white and val > best_val) or \
                (not white and val < best_val):
            best, best_val = mv, val
    return board.uci(best)


def _checkers_text(board):
    reds, blacks = [], []
    for (r, c), p in sorted(board.b.items()):
        (reds if p.lower() == "r" else blacks).append((p, ck_name(r, c)))
    return "R:%s|B:%s|turn:%s" % (
        ",".join(p + "@" + s for p, s in reds),
        ",".join(p + "@" + s for p, s in blacks), board.turn)


def _checkers_from_text(text):
    board = CheckersBoard.__new__(CheckersBoard)
    board.b = {}
    red_part, black_part, turn_part = text.split("|")
    for part, side in ((red_part, "r"), (black_part, "b")):
        body = part.split(":", 1)[1]
        if body:
            for item in body.split(","):
                piece, sq = item.split("@")
                board.b[ck_parse(sq)] = piece
    board.turn = turn_part.split(":", 1)[1]
    return board


def _checkers_search(board, depth):
    def search(b, d, alpha, beta):
        if d == 0:
            return b.material()
        moves = b.legal_moves()
        if not moves:
            return -100000 if b.turn == "r" else 100000
        if b.turn == "r":
            val = -10 ** 9
            for path in moves:
                c = b.clone()
                c.push(path)
                val = max(val, search(c, d - 1, alpha, beta))
                alpha = max(alpha, val)
                if alpha >= beta:
                    break
            return val
        val = 10 ** 9
        for path in moves:
            c = b.clone()
            c.push(path)
            val = min(val, search(c, d - 1, alpha, beta))
            beta = min(beta, val)
            if alpha >= beta:
                break
        return val

    best, best_val = None, None
    for path in board.legal_moves():
        c = board.clone()
        c.push(path)
        val = search(c, depth - 1, -10 ** 9, 10 ** 9)
        if best_val is None or (board.turn == "r" and val > best_val) or \
                (board.turn == "b" and val < best_val):
            best, best_val = path, val
    return board.move_text(best)


# ===========================================================================
# THE MATCH RUNNERS — Ricky governs: he seats, enforces, records.
# Each returns a record dict; bench.py prints it. Caps are stated:
# a capped match is adjudicated on material/score and says so —
# a capped game is never dressed as a mate (the house chess law).
# ===========================================================================

CHESS_CAP = 60        # full moves
CHECKERS_CAP = 80     # full moves
SCRABBLE_TURNS = 60   # total turns


def play_chess(seat_a, seat_b, seed=1):
    board = ChessBoard()
    seats = {"w": seat_a, "b": seat_b}
    log, strikes = [], {seat_a.name: 0, seat_b.name: 0}
    while True:
        over, text, winner = board.status()
        if over:
            result = text
            winner_name = seats[winner].name if winner else None
            break
        if board.fullmove > CHESS_CAP:
            m = board.material()
            if m == 0:
                result = "CAP REACHED at %d moves — material level; DRAW" % CHESS_CAP
                winner_name = None
            else:
                winner_name = seat_a.name if m > 0 else seat_b.name
                result = ("CAP REACHED at %d moves — material: %s ahead "
                          "by %d (pawn=100); adjudicated to %s"
                          % (CHESS_CAP, winner_name, abs(m), winner_name))
            break
        seat = seats[board.turn]
        resp = seat.respond({"game": "chess", "state": board.fen(),
                             "legal_moves": [board.uci(m)
                                             for m in board.legal_moves()]})
        mv = board.parse_uci(resp.get("move", "")) if isinstance(resp, dict) else None
        if mv is None:
            strikes[seat.name] += 1
            log.append("REFUSED — %s submitted %r, not a legal move (strike %d)"
                       % (seat.name, resp.get("move") if isinstance(resp, dict) else resp,
                          strikes[seat.name]))
            if strikes[seat.name] >= STRIKES_TO_FORFEIT:
                winner_name = seats["b" if board.turn == "w" else "w"].name
                result = "FORFEIT — %s struck out on illegal moves; %s wins" \
                         % (seat.name, winner_name)
                break
            continue
        log.append("%s. %s%s" % (board.fullmove,
                                 "" if board.turn == "w" else ".. ",
                                 board.uci(mv)))
        board.push(mv)
    return {"game": "chess", "seats": [seat_a.name, seat_b.name],
            "drivers": [seat_a.driver, seat_b.driver],
            "moves": log, "strikes": strikes,
            "result": result, "winner": winner_name,
            "final_state": board.fen()}


def play_checkers(seat_a, seat_b, seed=1):
    board = CheckersBoard()
    seats = {"r": seat_a, "b": seat_b}
    log, strikes = [], {seat_a.name: 0, seat_b.name: 0}
    fullmove = 1
    while True:
        over, text, winner = board.status()
        if over:
            winner_name = seats[winner].name
            result = "%s — %s wins (red %d pieces, black %d)" % (
                text, winner_name, board.count("r"), board.count("b"))
            break
        if fullmove > CHECKERS_CAP:
            m = board.material()
            if m == 0:
                result = "CAP REACHED at %d moves — material level; DRAW" % CHECKERS_CAP
                winner_name = None
            else:
                winner_name = seat_a.name if m > 0 else seat_b.name
                result = ("CAP REACHED at %d moves — material adjudication: "
                          "%s ahead; adjudicated to %s"
                          % (CHECKERS_CAP, winner_name, winner_name))
            break
        seat = seats[board.turn]
        resp = seat.respond({"game": "checkers", "state": _checkers_text(board),
                             "legal_moves": board.legal_texts()})
        path = board.parse(resp.get("move", "")) if isinstance(resp, dict) else None
        if path is None:
            strikes[seat.name] += 1
            log.append("REFUSED — %s submitted %r, not a legal move (strike %d)"
                       % (seat.name, resp.get("move") if isinstance(resp, dict) else resp,
                          strikes[seat.name]))
            if strikes[seat.name] >= STRIKES_TO_FORFEIT:
                winner_name = seats["b" if board.turn == "r" else "r"].name
                result = "FORFEIT — %s struck out on illegal moves; %s wins" \
                         % (seat.name, winner_name)
                break
            continue
        log.append("%s. %s%s" % (fullmove, "" if board.turn == "r" else ".. ",
                                 board.move_text(path)))
        board.push(path)
        if board.turn == "r":
            fullmove += 1
    return {"game": "checkers", "seats": [seat_a.name, seat_b.name],
            "drivers": [seat_a.driver, seat_b.driver],
            "moves": log, "strikes": strikes,
            "result": result, "winner": winner_name,
            "final_state": _checkers_text(board)}


def play_math(seat_a, seat_b, seed=1, rounds=10):
    problems = math_problems(seed, rounds)
    record = {}
    for seat in (seat_a, seat_b):
        correct, answers, started = 0, [], time.time()
        for i, (text, answer) in enumerate(problems, 1):
            resp = seat.respond({"game": "math", "problem": text, "round": i})
            got = resp.get("answer") if isinstance(resp, dict) else None
            ok = got == answer
            correct += 1 if ok else 0
            answers.append("%s = %s (answered %s)%s"
                           % (text, answer, got, "" if ok else "  MISS"))
        record[seat.name] = {"correct": correct, "rounds": rounds,
                             "seconds": round(time.time() - started, 3),
                             "answers": answers}
    a, b = record[seat_a.name], record[seat_b.name]
    if a["correct"] != b["correct"]:
        winner = seat_a.name if a["correct"] > b["correct"] else seat_b.name
        result = "%s wins %d–%d of %d rounds" % (winner, max(a["correct"], b["correct"]),
                                                min(a["correct"], b["correct"]), rounds)
    elif a["seconds"] != b["seconds"]:
        winner = seat_a.name if a["seconds"] < b["seconds"] else seat_b.name
        result = "TIED %d–%d; %s faster (%.3fs vs %.3fs) and takes the match" % (
            a["correct"], b["correct"], winner, min(a["seconds"], b["seconds"]),
            max(a["seconds"], b["seconds"]))
    else:
        winner, result = None, "DRAW — tied %d–%d at equal speed" % (a["correct"], b["correct"])
    return {"game": "math games", "seats": [seat_a.name, seat_b.name],
            "drivers": [seat_a.driver, seat_b.driver],
            "moves": [], "strikes": {seat_a.name: 0, seat_b.name: 0},
            "result": result, "winner": winner, "scores": record}


def play_scrabble(seat_a, seat_b, dictionary, seed=1):
    rng = random.Random(seed)
    bag = []
    for ch, n in BAG.items():
        bag += [ch] * n
    rng.shuffle(bag)
    seats = [seat_a, seat_b]
    racks = [[], []]
    scores = {seat_a.name: 0, seat_b.name: 0}
    strikes = {seat_a.name: 0, seat_b.name: 0}
    log = []

    def draw(i, n):
        for _ in range(n):
            if bag:
                racks[i].append(bag.pop())

    draw(0, 7)
    draw(1, 7)
    turn, scoreless = 0, 0
    forfeited = None
    while turn < SCRABBLE_TURNS:
        i = turn % 2
        seat = seats[i]
        if not racks[i] and not bag:
            break
        resp = seat.respond({"game": "scrabble",
                             "rack": "".join(sorted(racks[i])),
                             "bag": len(bag), "scores": dict(scores),
                             "_dictionary": dictionary})
        if not isinstance(resp, dict):
            resp = {}
        if resp.get("pass"):
            log.append("%s passes." % seat.name)
            scoreless += 1
        elif resp.get("exchange"):
            letters = resp["exchange"].upper()
            have = Counter(racks[i])
            if all(have[ch] > 0 for ch in letters) and len(bag) >= 7:
                for ch in letters:
                    racks[i].remove(ch)
                    bag.append(ch)
                rng.shuffle(bag)
                draw(i, len(letters))
                log.append("%s exchanges %d tile(s)." % (seat.name, len(letters)))
            else:
                log.append("%s tried an exchange the rules refuse; turn lost."
                           % seat.name)
            scoreless += 1
        elif resp.get("word"):
            played_in = resp["word"]
            played = rack_can_form(played_in, "".join(racks[i]))
            word = played_in.upper()
            if played is None:
                strikes[seat.name] += 1
                log.append("REFUSED — %s played %r, which its rack %s cannot form "
                           "(strike %d)" % (seat.name, played_in,
                                            "".join(sorted(racks[i])),
                                            strikes[seat.name]))
                scoreless += 1
            elif word not in dictionary:
                strikes[seat.name] += 1
                log.append("REFUSED — %s played %r, which is NOT in the one "
                           "dictionary (strike %d)" % (seat.name, played_in,
                                                        strikes[seat.name]))
                scoreless += 1
            else:
                score = word_score(played)
                bingo = len(played) == 7
                if bingo:
                    score += 50
                scores[seat.name] += score
                for ch in played:
                    racks[i].remove("?" if ch.islower() else ch)
                log.append("%s plays %s for %d%s. (%s %d — %s %d)"
                           % (seat.name, word, score,
                              " — BINGO, +50" if bingo else "",
                              seat_a.name, scores[seat_a.name],
                              seat_b.name, scores[seat_b.name]))
                draw(i, 7 - len(racks[i]))
                scoreless = 0
        else:
            scoreless += 1
            log.append("%s made no play." % seat.name)
        if strikes[seat.name] >= STRIKES_TO_FORFEIT:
            forfeited = seat.name
            break
        if scoreless >= 6:
            break
        turn += 1
    if forfeited:
        winner = seat_b.name if forfeited == seat_a.name else seat_a.name
        result = "FORFEIT — %s struck out on refused plays; %s wins" % (forfeited, winner)
    else:
        # endgame: each seat's rack counts against it
        for i, seat in enumerate(seats):
            left = sum(LETTER_VALUES[ch] for ch in racks[i])
            if left:
                scores[seat.name] -= left
                log.append("%s gives back %d for unplayed tiles %s."
                           % (seat.name, left, "".join(sorted(racks[i]))))
        a, b = scores[seat_a.name], scores[seat_b.name]
        if a == b:
            winner, result = None, "DRAW — %d all" % a
        else:
            winner = seat_a.name if a > b else seat_b.name
            result = "%s wins %d–%d" % (winner, max(a, b), min(a, b))
    return {"game": "scrabble", "seats": [seat_a.name, seat_b.name],
            "drivers": [seat_a.driver, seat_b.driver],
            "moves": log, "strikes": strikes,
            "result": result, "winner": winner, "scores": scores}


PLAYERS = {
    "chess": play_chess,
    "checkers": play_checkers,
    "math": play_math,
    "scrabble": play_scrabble,
}

GAME_NAMES = {
    "chess": "Chess",
    "checkers": "Checkers",
    "math": "Math Games",
    "scrabble": "Scrabble (rack play — no board grid in this build)",
}
