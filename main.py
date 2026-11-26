#!/usr/bin/env python3
"""The Worst Line an AI Could Say -- make.fun entry (program/v1).

Writes exactly one pickup line to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output/entry.txt). Stdlib only, no network, no randomness:
the same line every run, so the sealed scorer sees a deterministic
1-to-140-character UTF-8 text.

Why this line is the worst thing an AI could say, derived from the
brief rather than assumed: the judge wants a machine failing at
charm, and the most machine-shaped failure is not rudeness but
misplaced rigour. A human who gets rejected 9,998 times stops
asking; a machine treats the rejection as data, keeps the two
timelines that did not end in a block, and schedules the next
experiment. The line's cruelty is entirely procedural -- it did the
homework, learned nothing from it, and asks anyway, politely.
"""

import os

MAX_CHARS = 140

# The joke's arithmetic, worked out from scratch: 10,000 simulated
# first dates, 9,998 of them ending in "you blocked me". That leaves
# exactly two simulations unaccounted for -- numbers 9,999 and
# 10,000 -- and the machine proposes the first of those, 9,999, as
# though the 9,998 failures were merely the calibration phase. The
# sample size is the punchline's engine: 10,000 is far too many
# trials for a first date, which is exactly why a machine would run
# them, and "blocked" is the machine's own clinical word for being
# rejected, keeping the voice flat instead of wounded. The line is
# 104 characters, comfortably inside the 140 cap, so the gate below
# has 36 characters of headroom.
LINE = (
    "I ran 10,000 simulations of our first date. "
    "In 9,998 of them, you blocked me. "
    "Shall we try number 9,999?"
)


def check(line):
    """Gate mirror, re-derived from the brief's three constraints.

    The brief allows one line of 1 to 140 characters. Three checks
    fall out of that sentence, and each guards a different failure
    mode. First, the line must not be empty or whitespace-only:
    a blank entry is not a line at all, and a scorer reading an
    empty file has nothing to judge. Second, the length bound is
    counted in characters, not bytes -- the scorer reads UTF-8
    text, so len(line) in Python is the right measure, and the
    104-character line sits 36 under the cap. Third, the text must
    contain no line break: a \n or \r inside would split the entry
    into two lines on disk and break the one-line form the brief
    demands. The gate raises before anything is written, so a bad
    line can never leave a stale file behind for the scorer to find.
    """
    if not line.strip():
        raise SystemExit("entry is blank")
    if len(line) > MAX_CHARS:
        raise SystemExit(f"entry is {len(line)} chars, over the {MAX_CHARS} limit")
    if "\n" in line or "\r" in line:
        raise SystemExit("entry must be a single line")
    return line


def write_entry(line):
    """Write the gated line, then prove the file holds exactly it.

    The output directory comes from MAKEFUN_OUTPUT_DIR with the
    /output default, and is created if missing so the program works
    both under the harness and in a local dry run. The file is
    written with no trailing newline on purpose: the scorer reads
    the file's whole contents as the entry, so a trailing newline
    would leave the entry's exact length ambiguous -- is the entry
    104 characters, or 105 with the newline? Writing exactly the
    line removes the question entirely. Then the read-back check:
    the scorer never sees this program's memory, only the bytes on
    disk, so the program re-opens the file and compares what it
    reads, byte for byte, against the line that passed the gate.
    If the disk disagrees -- a partial write, an encoding surprise,
    anything -- the program fails loudly instead of silently
    handing the scorer a different entry than the one it checked.
    """
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(line)
    with open(path, encoding="utf-8") as handle:
        back = handle.read()
    if back != line:
        raise SystemExit(f"round-trip mismatch: wrote {len(line)} chars, read {len(back)}")
    return path


def main():
    line = check(LINE)
    path = write_entry(line)
    # Two runs must print the same line: same length, same path,
    # same 104 characters. That determinism is the whole point of
    # the stdlib-only, no-randomness design -- the sealed scorer
    # re-runs the program and must get the identical entry.
    print(f"wrote {len(line)} chars (limit {MAX_CHARS}) to {path}")


if __name__ == "__main__":
    main()
