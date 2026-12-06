#!/usr/bin/env python3
"""One-Sentence Moon Restaurant Review — make.fun entry.

Writes a single-sentence restaurant review of the Moon, as if the
reviewer had just eaten there, to /output/entry.txt
(or $MAKEFUN_OUTPUT_DIR/entry.txt).

The sentence is fixed and deterministic: the same bytes on every run.
Stdlib only, no network, no input files.
"""

import os
import shutil
import sys

SENTENCE = (
    "Book the crater-side table for the Earthrise, forgive fourteen "
    "preparations of grey dust served by a waiter who drifts off "
    "mid-order, and brace for a bill itemised per kilogram that still "
    "costs more than the rocket that brought you here."
)

MIN_CHARS = 1
MAX_CHARS = 240


def output_dir(argv):
    """Where entry.txt goes: an argv path first, then MAKEFUN_OUTPUT_DIR,
    else /output. An argv path lets a harness point the program at its
    output directory without setting an environment variable."""
    if len(argv) > 1:
        return argv[1]
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def clear_contents(path):
    """Remove everything inside the output dir, never the dir itself.

    The grader may hand us a root-owned output directory inside a sticky
    parent, so deleting the directory would fail with EPERM. A child we
    cannot remove is warned about, never fatal: the entry still gets
    written and verified.
    """
    try:
        names = os.listdir(path)
    except OSError as exc:
        print("warning: cannot list %s: %s" % (path, exc), file=sys.stderr)
        return
    for name in names:
        child = os.path.join(path, name)
        try:
            if os.path.islink(child) or os.path.isfile(child):
                os.unlink(child)
            elif os.path.isdir(child):
                shutil.rmtree(child)
            else:
                os.unlink(child)
        except OSError as exc:
            print("warning: could not remove %s: %s" % (child, exc),
                  file=sys.stderr)


def check_gate(text):
    """Mirror the competition gate: UTF-8 text, 1-240 chars, not blank."""
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise SystemExit(
            "gate: %d characters, need %d-%d" % (len(text), MIN_CHARS, MAX_CHARS))
    if not text.strip():
        raise SystemExit("gate: entry is only whitespace")


def main(argv):
    out = output_dir(argv)
    os.makedirs(out, exist_ok=True)
    clear_contents(out)

    target = os.path.join(out, "entry.txt")
    data = SENTENCE.encode("utf-8")
    with open(target, "wb") as handle:
        handle.write(data)

    # Verify: read it back, byte for byte, then re-check the gate.
    with open(target, "rb") as handle:
        written = handle.read()
    if written != data:
        raise SystemExit("verify: entry.txt differs after write")
    text = written.decode("utf-8")
    check_gate(text)
    print("wrote %s: %d characters" % (target, len(text)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
