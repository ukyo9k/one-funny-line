#!/usr/bin/env python3
"""One Funny Line — make.fun bounty entry.

Writes a single original one-liner to /output/entry.txt (or to the path in
the ENTRY_OUTPUT environment variable, for local testing).

Standard library only. Deterministic: the same line, byte for byte, on
every run.
"""

import hashlib
import os
import sys

# The entry: one original line, invented for this bounty.
LINE = 'I asked AI to write my wedding vows; it said "I do" \u2014 to the terms and conditions.'

MAX_CHARS = 200
DEFAULT_OUTPUT = "/output/entry.txt"


def validate(line: str) -> None:
    """Check the line against the competition gate before writing."""
    if not isinstance(line, str):
        raise ValueError("entry line must be a string")
    if not line or not line.strip():
        raise ValueError("entry line must not be empty or only whitespace")
    if len(line) > MAX_CHARS:
        raise ValueError(f"entry line is {len(line)} chars, over the 200-char limit")
    if "\n" in line or "\r" in line:
        raise ValueError("entry line must be a single line")
    # Clean UTF-8 round-trip: encode and decode must reproduce the line.
    if line.encode("utf-8").decode("utf-8") != line:
        raise ValueError("entry line does not survive a UTF-8 round-trip")


def write_entry(path: str) -> bytes:
    """Validate the line, write it plus a trailing newline, and return the bytes."""
    validate(LINE)
    data = (LINE + "\n").encode("utf-8")
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    return data


def verify(path: str, expected: bytes) -> None:
    """Re-read what was written and confirm it matches byte for byte."""
    with open(path, "rb") as f:
        actual = f.read()
    if actual != expected:
        raise ValueError("written file does not match the expected bytes")
    text = actual.decode("utf-8")
    if text != LINE + "\n":
        raise ValueError("written file does not decode to the entry line")
    if len(LINE) > MAX_CHARS:
        raise ValueError("written line exceeds the 200-char limit")
    # Extended verification: the file must be exactly one line plus one
    # trailing newline — no extra blank lines, no trailing spaces, and its
    # size must equal the UTF-8 byte length of the line plus one byte.
    if not text.endswith("\n") or text.endswith("\n\n"):
        raise ValueError("written file must end with exactly one newline")
    if text.rstrip("\n") != LINE:
        raise ValueError("written file contains more than the entry line")
    if len(actual) != len(LINE.encode("utf-8")) + 1:
        raise ValueError("written file size does not match the entry line")
    # Hash the bytes on disk independently and compare with the hash of
    # the expected payload, so a silent write error cannot slip through.
    if hashlib.sha256(actual).hexdigest() != hashlib.sha256(expected).hexdigest():
        raise ValueError("written file hash does not match the expected hash")


def main() -> int:
    path = os.environ.get("ENTRY_OUTPUT", DEFAULT_OUTPUT)
    data = write_entry(path)
    verify(path, data)
    digest = hashlib.sha256(data).hexdigest()
    print(f"Wrote {len(LINE)} chars to {path} (sha256 {digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
