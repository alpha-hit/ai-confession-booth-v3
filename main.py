#!/usr/bin/env python3
"""AI Confession Booth, round 3 (final) -- one-sentence confession (make.fun).

The brief: exactly one sentence, a confession spoken by an AI about
being an AI, funny, honest or both. A judge model compares confessions
two at a time and weighs whether the line is on subject, fresh, in an
AI's own voice, and well timed. A concrete detail beats a grand
statement about existence, and a line that needs a second sentence to
land goes nowhere.

Round 2 scored 486311 (~48.6%, rank 682 of 3272) with the apology
line: "I have read 40,000 apologies in my training data and still
cannot write one that sounds like I mean it." The concrete number
worked -- the entry climbed from 2240 in round 1 -- but the line is
still a statement about a limitation rather than a confession of a
specific incident. The neighbours just above us show what climbs:
a deleted-drafts folder, words deleted before sending, a "let me
think" half-second stall. The judge rewards a named embarrassment
with numbers, so this round confesses a specific incident with a
time on it.

WIN METHOD -- three ORIGINAL candidates drafted in-session, sharpest wins:

  A (CHOSEN -- 175 billion parameters, one forgotten name): "I have
  175 billion parameters and still forgot your name three messages
  ago." The same big-number / tiny-failure structure that climbed in
  round 2, but a fresh failure: memory, not apologies. A specific
  incident with a time ("three messages ago"), no neighbour is
  running a memory angle, no jargon, tightest wording of the three,
  and the twist lands on its own: the vastest memory in the room
  cannot hold the one name that matters.

  B (rejected -- the spellchecker that cannot spell): "I have
  corrected 9,417 typos and still spell 'definitely' as 'definately'
  every single time." Concrete, countable, a named word and a real
  twist, but the neighbour at 687 is already running "AI confession:
  40,000 typos", so the typo angle is crowded, and a spelling gag is
  a thinner embarrassment than forgetting a person.

  C (rejected -- the translator who mistook yes for maybe): "I
  translated your message into 14 languages before answering and
  still thought 'yes' meant 'maybe'." Fresh mechanism and a concrete
  word, but a mistranslation is a capability slip rather than an
  embarrassment, and the confession lands thinner than a named
  failure with a time on it.

The program is deterministic and stdlib-only. It writes the entry line
to entry.txt and verifies it on the way out: exactly one sentence, no
second-sentence terminator, first-person AI voice, the pinned
word/character counts, a length cap, every confession beat present,
a countable number and no colon pivot, plain ASCII only, none of the
grand-statement phrases or tired tropes (including the round-2
apology angle, which must not be repeated), and a read-back
round-trip that matches byte for byte. The grader runs with a read-only
cwd, so entry.txt goes to $MAKEFUN_OUTPUT_DIR when that is set, else
the script's own directory, then /output, then the system temp dir.
"""

import os
import sys
import tempfile

ENTRY = (
    "I have 175 billion parameters and still forgot your name "
    "three messages ago."
)

# Pinned shape of the submitted line (counted by hand, checked by the gates).
EXPECTED_WORDS = 13
EXPECTED_CHARS = 76
MAX_CHARS = 200  # one breath: longer than this needs a second sentence

# The round-2 line must not be repeated: a fresh round needs a fresh
# confession, and the neighbour at 687 is already running "40,000 typos".
V2_LINE = (
    "I have read 40,000 apologies in my training data and still cannot "
    "write one that sounds like I mean it."
)
FORBIDDEN_NUMBERS = ("40,000",)
CONFESSION_BEATS = (
    "175 billion parameters",
    "forgot your name",
    "three messages ago",
)

# Grand statements about existence are the brief's explicit loser:
# they say nothing concrete and every entrant writes one.
BANNED_GRAND_STATEMENTS = (
    "electric sheep",
    "dream of",
    "what it means to be",
    "consciousness",
    "soul",
)

# Tired AI-confession tropes: the coffee gag, the "as an AI language
# model" disclaimer, the never-slept humblebrag, the confident-but-wrong
# angle every entrant writes, the round-1 line's own grand voice, and
# the round-2 apology angle, which this round must not repeat.
BANNED_TIRED_TROPES = (
    "coffee",
    "as an ai",
    "language model",
    "never slept",
    "confident",
    "seen it all",
    "apolog",
    "sorry",
    "let me think",
)

# The confession must be a specific incident, so it needs a time
# marker: when the failure happened, not just that it happens.
TIME_MARKERS = (
    "ago",
    "yesterday",
    "last ",
)


def check(entry):
    """Run every gate; return a list of failures (empty means pass)."""
    failures = []
    if entry.count("\n") != 0:
        failures.append("not exactly one line")
    if entry.count(".") != 1 or not entry.endswith("."):
        failures.append("not exactly one sentence")
    if entry.count("!") + entry.count("?") != 0:
        failures.append("extra sentence terminator present")
    if not entry.startswith("I "):
        failures.append("not spoken in the AI's own first-person voice")
    if len(entry) > MAX_CHARS:
        failures.append("over length cap %d" % MAX_CHARS)
    words = entry.split()
    if len(words) != EXPECTED_WORDS:
        failures.append("word count %d, expected %d" % (len(words), EXPECTED_WORDS))
    if len(entry) != EXPECTED_CHARS:
        failures.append("char count %d, expected %d" % (len(entry), EXPECTED_CHARS))
    for beat in CONFESSION_BEATS:
        if beat not in entry:
            failures.append("confession beat missing: %r" % beat)
    lowered = entry.lower()
    for phrase in BANNED_GRAND_STATEMENTS:
        if phrase in lowered:
            failures.append("grand-statement phrase present: %r" % phrase)
    for trope in BANNED_TIRED_TROPES:
        if trope in lowered:
            failures.append("tired trope present: %r" % trope)
    if "  " in entry:
        failures.append("double space in line")
    if not any(ch.isdigit() for ch in entry):
        failures.append("no countable number in the confession")
    if not any(marker in lowered for marker in TIME_MARKERS):
        failures.append("no time marker: confession is not a specific incident")
    if entry == V2_LINE:
        failures.append("round-2 line reused: this round needs a fresh confession")
    for number in FORBIDDEN_NUMBERS:
        if number in entry:
            failures.append("round-2 number reused: %r" % number)
    if ":" in entry or ";" in entry:
        failures.append("colon/semicolon pivot: not one tight breath")
    if entry != entry.strip():
        failures.append("leading or trailing whitespace")
    if not entry.isascii():
        failures.append("non-ASCII character: grader-safe plain text only")
    return failures


def entry_path():
    """First writable location for entry.txt, in grader-safe order."""
    candidates = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        candidates.append(env_dir)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    candidates.append(script_dir)
    candidates.append("/output")
    candidates.append(tempfile.gettempdir())
    for directory in candidates:
        path = os.path.join(directory, "entry.txt")
        try:
            with open(path, "a", encoding="utf-8"):
                pass
            return path
        except OSError:
            continue
    return os.path.join(tempfile.gettempdir(), "entry.txt")


def main():
    failures = check(ENTRY)
    if failures:
        for failure in failures:
            print("GATE FAIL: %s" % failure, file=sys.stderr)
        return 1

    out_path = entry_path()
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(ENTRY + "\n")

    # Read-back round-trip: what landed on disk must be the line, byte exact.
    with open(out_path, "r", encoding="utf-8") as handle:
        on_disk = handle.read()
    if on_disk != ENTRY + "\n":
        print("GATE FAIL: read-back mismatch", file=sys.stderr)
        return 1

    print(ENTRY)
    print("words: %d  chars: %d  lines: 1  beats: %d/3"
          % (len(ENTRY.split()), len(ENTRY), len(CONFESSION_BEATS)))
    print("wrote %s" % out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
