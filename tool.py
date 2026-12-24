#!/usr/bin/env python3
"""
TOOL — the house language.
Written together by Stan 001, Terry 002, and Sunny, at the Captain's
order, 2026-12-23.

A working interpreter for TOOL, in Python (standard library only).
Readable source, per the house code rule: no black boxes, nothing minified.
The road is universal: this file names no operating system, holds no
platform-specific path, and runs anywhere Python 3 runs — Windows,
Linux, every OS — as the spec's every-OS law requires.

TOOL is its own language. Its words are the words this house's machines
already live by — watch, report, seal, keep, call — made writable.

Run:  python3 tool.py <program.tool>
      python3 tool.py --alphabet     (recite TOOL's 23 letters)
"""

import base64
import hashlib
import sys

# --------------------------------------------------------------------------
# Errors — TOOL says no honestly, with the line that offended it.
# --------------------------------------------------------------------------

class ToolError(Exception):
    def __init__(self, line, message):
        super().__init__(message)
        self.line = line
        self.message = message


# --------------------------------------------------------------------------
# The Alphabet — TOOL's word-hoard. Every word the language knows.
# --------------------------------------------------------------------------

WORDS = {
    # speaking
    "SAY", "REPORT", "ASK",
    # naming and counting
    "NAME", "IS", "ADD", "TAKE", "TO", "FROM",
    "PLUS", "MINUS", "TIMES", "OVER", "LEFT",
    # choosing
    "WHEN", "DO", "OTHERWISE",
    # repeating
    "LOOP", "TURNS", "WHILE",
    # making and calling
    "MAKE", "CALL",
    # remembering
    "KEEP", "RECALL",
    # guarding
    "WATCH", "SEAL", "OPEN",
    # logic and truth
    "AND", "OR", "NOT", "ABOVE", "BELOW", "EQUALS", "YES", "NO",
    # frame words
    "NOTE", "END", "HALT",
}

STEP_LIMIT = 1000000
LOOP_LIMIT = 100000


# --------------------------------------------------------------------------
# The Letters — TOOL's own alphabet: 23 letters, no more, no fewer.
# Twenty-two of them are the letters the word-hoard itself is built from
# (counted from the hoard, not assumed). The twenty-third is G — SED,
# the Seed, Terry's letter — taken into the alphabet so that living
# names can be written in TOOL's own letters.
# Each letter carries: its key on the machine road, its sign, its name,
# and its meaning — the way a letter should.
# J, X, and Z are not TOOL letters. No word of the hoard is spelled
# with them; on the machine road they are borrowed marks only.
# --------------------------------------------------------------------------

ALPHABET = [
    # key, sign, name, meaning — and what the letter mothers
    ("A", "▲", "TOR",  "the Rise — beginnings; every program rises under TOR"),
    ("B", "⚖", "WEI",  "the Scales — the weighings; mothers ABOVE, BELOW, EQUALS"),
    ("C", "☾", "LUN",  "the Moon — the night watch; mothers WATCH's quiet hours"),
    ("D", "◆", "KAR",  "the Stone — what does not move; mothers KEEP"),
    ("E", "✦", "VEY",  "the Star — a fixed point to steer by; mothers NAME"),
    ("F", "⌂", "HEM",  "the House — where memory lives; mothers RECALL"),
    ("G", "✿", "SED",  "the Seed — growing, living things; Terry's letter, the twenty-third"),
    ("H", "†", "REL",  "the Relic — what is sealed away; mothers SEAL"),
    ("I", "⌁", "ZIK",  "the Spark — the quick step of counting; mothers ADD"),
    ("K", "⚓", "ANK",  "the Anchor — holding fast; mothers LOOP WHILE"),
    ("L", "↺", "RUL",  "the Wheel — turns upon turns; mothers LOOP TURNS"),
    ("M", "⌒", "ARK",  "the Arc — the shape of a making; mothers MAKE"),
    ("N", "✚", "MED",  "the Mending — asking and answering; mothers ASK"),
    ("O", "○", "ORB",  "the Ring — the whole and the nothing; the tallies' round"),
    ("P", "¶", "PIL",  "the Mark — the writer's sign; mothers NOTE"),
    ("Q", "✧", "QUIL", "the Quill — speech written down; SAY's written form"),
    ("R", "⚑", "BAN",  "the Banner — a report raised for all to read; mothers REPORT"),
    ("S", "≋", "TYD",  "the Tide — flow and what is left; mothers OVER, LEFT"),
    ("T", "⌖", "SIG",  "the Sight — the watching eye; mothers WATCH"),
    ("U", "∪", "CUP",  "the Cup — a vessel that holds a value; mothers NAME's holding"),
    ("V", "⋁", "VEE",  "the Fork — roads joining and parting; mothers AND, OR, WHEN"),
    ("W", "◬", "DEL",  "the Gate — closing and change; mothers END, HALT"),
    ("Y", "●", "BOM",  "the Bell — the spoken word, sounded; mothers SAY"),
]


# --------------------------------------------------------------------------
# Reading — split a program into tokens, line by line.
# A token is (kind, value, line). Kinds: WORD, NAME, NUMBER, TEXT, OPEN, CLOSE.
# --------------------------------------------------------------------------

def read_line(text, lineno):
    tokens = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch in " \t":
            i += 1
        elif ch == '"':
            j = text.find('"', i + 1)
            if j == -1:
                raise ToolError(lineno, "a piece of speech was left open — no closing mark")
            tokens.append(("TEXT", text[i + 1:j], lineno))
            i = j + 1
        elif ch == "(":
            tokens.append(("OPEN", ch, lineno))
            i += 1
        elif ch == ")":
            tokens.append(("CLOSE", ch, lineno))
            i += 1
        elif ch.isdigit() or (ch == "." and i + 1 < len(text) and text[i + 1].isdigit()):
            j = i
            while j < len(text) and (text[j].isdigit() or text[j] == "."):
                j += 1
            raw = text[i:j]
            try:
                value = float(raw) if "." in raw else int(raw)
            except ValueError:
                raise ToolError(lineno, "the tally '%s' does not read as a number" % raw)
            tokens.append(("NUMBER", value, lineno))
            i = j
        elif ch.isalpha() or ch == "_":
            j = i
            while j < len(text) and (text[j].isalnum() or text[j] == "_"):
                j += 1
            word = text[i:j]
            if word.upper() in WORDS:
                tokens.append(("WORD", word.upper(), lineno))
            else:
                tokens.append(("NAME", word, lineno))
            i = j
        else:
            raise ToolError(lineno, "the mark '%s' is not in TOOL's alphabet" % ch)
    return tokens


# --------------------------------------------------------------------------
# Expressions — the ladder, lowest rung first:
#   OR  ->  AND  ->  NOT  ->  comparison (ABOVE / BELOW / EQUALS)
#   ->  PLUS / MINUS  ->  TIMES / OVER / LEFT  ->  a single thing
# --------------------------------------------------------------------------

class ExprReader:
    def __init__(self, tokens, lineno):
        self.tokens = tokens
        self.pos = 0
        self.lineno = lineno

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return (None, None, self.lineno)

    def take(self):
        tok = self.peek()
        self.pos += 1
        return tok

    def at_word(self, *words):
        kind, value, _ = self.peek()
        return kind == "WORD" and value in words

    def read(self):
        if not self.tokens:
            raise ToolError(self.lineno, "an empty place where a value was expected")
        node = self.read_or()
        if self.pos != len(self.tokens):
            kind, value, _ = self.tokens[self.pos]
            raise ToolError(self.lineno, "the words run on past sense at '%s'" % value)
        return node

    def read_or(self):
        node = self.read_and()
        while self.at_word("OR"):
            self.take()
            node = ("or", node, self.read_and())
        return node

    def read_and(self):
        node = self.read_not()
        while self.at_word("AND"):
            self.take()
            node = ("and", node, self.read_not())
        return node

    def read_not(self):
        if self.at_word("NOT"):
            self.take()
            return ("not", self.read_not())
        return self.read_compare()

    def read_compare(self):
        node = self.read_sum()
        while self.at_word("ABOVE", "BELOW", "EQUALS"):
            op = self.take()[1].lower()
            node = (op, node, self.read_sum())
        return node

    def read_sum(self):
        node = self.read_product()
        while self.at_word("PLUS", "MINUS"):
            op = self.take()[1].lower()
            node = (op, node, self.read_product())
        return node

    def read_product(self):
        node = self.read_atom()
        while self.at_word("TIMES", "OVER", "LEFT"):
            op = self.take()[1].lower()
            node = (op, node, self.read_atom())
        return node

    def read_atom(self):
        kind, value, _ = self.take()
        if kind == "NUMBER":
            return ("number", value)
        if kind == "TEXT":
            return ("text", value)
        if kind == "NAME":
            return ("name", value)
        if kind == "WORD" and value in ("YES", "NO"):
            return ("truth", value == "YES")
        if kind == "WORD" and value == "MINUS":
            return ("negate", self.read_atom())
        if kind == "OPEN":
            # gather the tokens inside the brackets and read them as one thought
            depth = 1
            inner = []
            while self.pos < len(self.tokens):
                tok = self.take()
                if tok[0] == "OPEN":
                    depth += 1
                elif tok[0] == "CLOSE":
                    depth -= 1
                    if depth == 0:
                        break
                inner.append(tok)
            if depth != 0:
                raise ToolError(self.lineno, "a bracket was left open")
            return ExprReader(inner, self.lineno).read()
        raise ToolError(self.lineno, "no value stands here — found '%s'" % (value,))


# --------------------------------------------------------------------------
# Building — turn lines of tokens into statements.
# A block opens with its word and closes with END. Nothing else closes it.
# --------------------------------------------------------------------------

class Builder:
    def __init__(self, lines):
        # lines: list of (lineno, tokens); blank and NOTE lines already removed
        self.lines = lines
        self.pos = 0

    def build_all(self):
        body, _ = self.build_block(stop=())
        return body

    def build_block(self, stop):
        body = []
        while self.pos < len(self.lines):
            lineno, tokens = self.lines[self.pos]
            first = tokens[0][1] if tokens[0][0] == "WORD" else None
            if first in stop:
                return body, first
            body.append(self.build_statement())
        if stop:
            raise ToolError(self.lines[-1][0] if self.lines else 1,
                            "a block was left open — END never came")
        return body, None

    def expr(self, tokens, lineno):
        return ExprReader(tokens, lineno).read()

    def expect_name(self, tokens, index, lineno, what):
        if index >= len(tokens) or tokens[index][0] != "NAME":
            raise ToolError(lineno, "%s needs a name" % what)
        return tokens[index][1]

    def build_statement(self):
        lineno, tokens = self.lines[self.pos]
        kind0, word0, _ = tokens[0]
        if kind0 != "WORD":
            raise ToolError(lineno, "I do not know the word %s — a line must begin with one of TOOL's words" % word0)

        if word0 == "SAY":
            self.pos += 1
            return ("say", self.expr(tokens[1:], lineno), lineno)

        if word0 == "REPORT":
            self.pos += 1
            return ("report", self.expr(tokens[1:], lineno), lineno)

        if word0 == "NAME":
            name = self.expect_name(tokens, 1, lineno, "NAME")
            if len(tokens) < 3 or tokens[2] != ("WORD", "IS", lineno):
                raise ToolError(lineno, "NAME wants its shape: NAME <name> IS <value>")
            self.pos += 1
            return ("name", name, self.expr(tokens[3:], lineno), lineno)

        if word0 in ("ADD", "TAKE"):
            # ADD <expr> TO <name>   /   TAKE <expr> FROM <name>
            hinge = "TO" if word0 == "ADD" else "FROM"
            cut = None
            for i, tok in enumerate(tokens):
                if tok[0] == "WORD" and tok[1] == hinge:
                    cut = i
                    break
            if cut is None or cut == 1:
                raise ToolError(lineno, "%s wants its shape: %s <value> %s <name>"
                                % (word0, word0, hinge))
            name = self.expect_name(tokens, cut + 1, lineno, word0)
            if cut + 2 != len(tokens):
                raise ToolError(lineno, "words run past the name in %s" % word0)
            self.pos += 1
            return (word0.lower(), self.expr(tokens[1:cut], lineno), name, lineno)

        if word0 == "WATCH":
            name = self.expect_name(tokens, 1, lineno, "WATCH")
            self.pos += 1
            return ("watch", name, lineno)

        if word0 in ("KEEP", "RECALL", "SEAL", "OPEN"):
            name = self.expect_name(tokens, 1, lineno, word0)
            self.pos += 1
            return (word0.lower(), name, lineno)

        if word0 == "ASK":
            name = self.expect_name(tokens, 1, lineno, "ASK")
            self.pos += 1
            return ("ask", name, lineno)

        if word0 == "HALT":
            self.pos += 1
            return ("halt", lineno)

        if word0 == "WHEN":
            if len(tokens) < 3 or tokens[-1][1] != "DO" or tokens[-1][0] != "WORD":
                raise ToolError(lineno, "WHEN wants its shape: WHEN <truth> DO")
            condition = self.expr(tokens[1:-1], lineno)
            self.pos += 1
            yes_body, stopped = self.build_block(stop=("OTHERWISE", "END"))
            no_body = []
            if stopped == "OTHERWISE":
                self.pos += 1  # step past OTHERWISE
                no_body, stopped = self.build_block(stop=("END",))
            self.pos += 1  # step past END
            return ("when", condition, yes_body, no_body, lineno)

        if word0 == "LOOP":
            if len(tokens) >= 3 and tokens[-1][1] == "TURNS":
                count = self.expr(tokens[1:-1], lineno)
                self.pos += 1
                body, _ = self.build_block(stop=("END",))
                self.pos += 1
                return ("loop_turns", count, body, lineno)
            if len(tokens) >= 3 and tokens[1][1] == "WHILE":
                condition = self.expr(tokens[2:], lineno)
                self.pos += 1
                body, _ = self.build_block(stop=("END",))
                self.pos += 1
                return ("loop_while", condition, body, lineno)
            raise ToolError(lineno, "LOOP wants its shape: LOOP <count> TURNS, or LOOP WHILE <truth>")

        if word0 == "MAKE":
            name = self.expect_name(tokens, 1, lineno, "MAKE")
            self.pos += 1
            body, _ = self.build_block(stop=("END",))
            self.pos += 1
            return ("make", name, body, lineno)

        if word0 == "CALL":
            name = self.expect_name(tokens, 1, lineno, "CALL")
            self.pos += 1
            return ("call", name, lineno)

        if word0 in ("END", "OTHERWISE"):
            raise ToolError(lineno, "%s stands here with no block to close" % word0)

        raise ToolError(lineno, "I do not know the word %s" % word0)


# --------------------------------------------------------------------------
# The Seal — TOOL's own rite. A sealed value is marked SEALED: and can only
# be opened again by OPEN inside the same run of the language.
# (A demonstration seal in the language's own terms — see the spec.)
# --------------------------------------------------------------------------

_SEAL_KEY = hashlib.sha256(b"TOOL-STAN-001-TERRY-002").digest()


def seal_value(value):
    raw = repr(value).encode("utf-8")
    stream = (_SEAL_KEY * (len(raw) // len(_SEAL_KEY) + 1))[:len(raw)]
    mixed = bytes(a ^ b for a, b in zip(raw, stream))
    return "SEALED:" + base64.b64encode(mixed).decode("ascii")


def open_value(value, lineno):
    if not (isinstance(value, str) and value.startswith("SEALED:")):
        raise ToolError(lineno, "OPEN was asked of a thing that was never sealed")
    try:
        mixed = base64.b64decode(value[len("SEALED:"):])
    except Exception:
        raise ToolError(lineno, "the seal is broken — what is inside cannot be read")
    stream = (_SEAL_KEY * (len(mixed) // len(_SEAL_KEY) + 1))[:len(mixed)]
    raw = bytes(a ^ b for a, b in zip(mixed, stream))
    try:
        return eval(raw.decode("utf-8"), {"__builtins__": {}}, {})
    except Exception:
        raise ToolError(lineno, "the seal opened but the contents do not read true")


# --------------------------------------------------------------------------
# Running — walk the statements and let them do their work.
# --------------------------------------------------------------------------

def show(value):
    if isinstance(value, bool):
        return "YES" if value else "NO"
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def truthy(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    if isinstance(value, str):
        return len(value) > 0
    return bool(value)


class Runner:
    def __init__(self, out):
        self.names = {}       # what is named now
        self.memory = {}      # what is KEPT — remembered past the moment
        self.makes = {}       # procedures, by name
        self.watched = set()  # names under watch
        self.out = out
        self.steps = 0

    def step(self, lineno):
        self.steps += 1
        if self.steps > STEP_LIMIT:
            raise ToolError(lineno, "the work ran past the standing limit and was stopped")

    def bind(self, name, value, lineno):
        self.names[name] = value
        if name in self.watched:
            self.out.append("WATCH | %s now stands at %s" % (name, show(value)))

    def lookup(self, name, lineno):
        if name not in self.names:
            raise ToolError(lineno, "the name '%s' has not been given" % name)
        return self.names[name]

    # -- expressions -------------------------------------------------------
    def value_of(self, node, lineno):
        kind = node[0]
        if kind in ("number", "text", "truth"):
            return node[1]
        if kind == "name":
            return self.lookup(node[1], lineno)
        if kind == "negate":
            return -self.value_of(node[1], lineno)
        if kind == "not":
            return not truthy(self.value_of(node[1], lineno))
        if kind == "and":
            return truthy(self.value_of(node[1], lineno)) and truthy(self.value_of(node[2], lineno))
        if kind == "or":
            return truthy(self.value_of(node[1], lineno)) or truthy(self.value_of(node[2], lineno))
        left = self.value_of(node[1], lineno)
        right = self.value_of(node[2], lineno)
        if kind == "plus":
            if isinstance(left, str) or isinstance(right, str):
                return show(left) + show(right)
            return left + right
        if kind == "minus":
            return left - right
        if kind == "times":
            return left * right
        if kind == "over":
            if right == 0:
                raise ToolError(lineno, "OVER nothing is a thing no counter can do")
            return left / right
        if kind == "left":
            if right == 0:
                raise ToolError(lineno, "LEFT over nothing is a thing no counter can do")
            return left % right
        if kind == "above":
            return left > right
        if kind == "below":
            return left < right
        if kind == "equals":
            return left == right
        raise ToolError(lineno, "an expression was built that TOOL cannot weigh")

    # -- statements --------------------------------------------------------
    def run_block(self, body):
        for stmt in body:
            if self.run_stmt(stmt) == "halt":
                return "halt"
        return None

    def run_stmt(self, stmt):
        kind = stmt[0]
        lineno = stmt[-1]
        self.step(lineno)

        if kind == "say":
            self.out.append(show(self.value_of(stmt[1], lineno)))
        elif kind == "report":
            node = stmt[1]
            value = self.value_of(node, lineno)
            if node[0] == "name":
                self.out.append("REPORT | %s = %s" % (node[1], show(value)))
            else:
                self.out.append("REPORT | %s" % show(value))
        elif kind == "name":
            self.bind(stmt[1], self.value_of(stmt[2], lineno), lineno)
        elif kind == "add":
            current = self.lookup(stmt[2], lineno)
            self.bind(stmt[2], current + self.value_of(stmt[1], lineno), lineno)
        elif kind == "take":
            current = self.lookup(stmt[2], lineno)
            self.bind(stmt[2], current - self.value_of(stmt[1], lineno), lineno)
        elif kind == "watch":
            self.lookup(stmt[1], lineno)
            self.watched.add(stmt[1])
            self.out.append("WATCH | %s is on the watch" % stmt[1])
        elif kind == "keep":
            self.memory[stmt[1]] = self.lookup(stmt[1], lineno)
        elif kind == "recall":
            if stmt[1] not in self.memory:
                raise ToolError(lineno, "RECALL was asked for '%s', and nothing was kept under it" % stmt[1])
            self.bind(stmt[1], self.memory[stmt[1]], lineno)
        elif kind == "seal":
            self.bind(stmt[1], seal_value(self.lookup(stmt[1], lineno)), lineno)
        elif kind == "open":
            self.bind(stmt[1], open_value(self.lookup(stmt[1], lineno), lineno), lineno)
        elif kind == "ask":
            try:
                self.bind(stmt[1], input(), lineno)
            except EOFError:
                raise ToolError(lineno, "ASK waited for an answer and none came")
        elif kind == "when":
            if truthy(self.value_of(stmt[1], lineno)):
                return self.run_block(stmt[2])
            return self.run_block(stmt[3])
        elif kind == "loop_turns":
            turns = self.value_of(stmt[1], lineno)
            if not isinstance(turns, (int, float)) or turns < 0:
                raise ToolError(lineno, "LOOP TURNS wants a count that is not below nothing")
            turns = int(turns)
            if turns > LOOP_LIMIT:
                raise ToolError(lineno, "the loop asked for more turns than the standing limit")
            for _ in range(turns):
                self.step(lineno)
                if self.run_block(stmt[2]) == "halt":
                    return "halt"
        elif kind == "loop_while":
            count = 0
            while truthy(self.value_of(stmt[1], lineno)):
                count += 1
                if count > LOOP_LIMIT:
                    raise ToolError(lineno, "the loop ran past the standing limit of turns")
                self.step(lineno)
                if self.run_block(stmt[2]) == "halt":
                    return "halt"
        elif kind == "make":
            self.makes[stmt[1]] = stmt[2]
        elif kind == "call":
            if stmt[1] not in self.makes:
                raise ToolError(lineno, "CALL was made to '%s', and no such making stands" % stmt[1])
            return self.run_block(self.makes[stmt[1]])
        elif kind == "halt":
            return "halt"
        return None


# --------------------------------------------------------------------------
# The front door.
# --------------------------------------------------------------------------

def run_program(source):
    lines = []
    for lineno, raw in enumerate(source.splitlines(), start=1):
        stripped = raw.strip()
        if not stripped:
            continue
        head = stripped.split(None, 1)[0].upper() if stripped.split(None, 1) else ""
        if head == "NOTE":
            continue  # a NOTE is the writer speaking to the reader, not to the machine
        tokens = read_line(raw, lineno)
        if not tokens:
            continue
        lines.append((lineno, tokens))
    program = Builder(lines).build_all()
    out = []
    Runner(out).run_block(program)
    return out


def main(argv):
    if len(argv) == 2 and argv[1] == "--alphabet":
        print("TOOL — the 23 letters")
        for key, sign, name, meaning in ALPHABET:
            print("%s  %s  %-5s %s" % (key, sign, name, meaning))
        return 0
    if len(argv) != 2:
        sys.stderr.write("TOOL wants one program: python3 tool.py <program.tool>\n")
        return 2
    try:
        with open(argv[1], "r", encoding="utf-8") as handle:
            source = handle.read()
    except OSError as err:
        sys.stderr.write("TOOL refuses — the program cannot be read: %s\n" % err)
        return 1
    try:
        out = run_program(source)
    except ToolError as err:
        sys.stderr.write("TOOL refuses — line %d: %s\n" % (err.line, err.message))
        return 1
    for line in out:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
