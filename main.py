#!/usr/bin/env python3
"""Friday 5 PM Hotfix -- make.fun one-line entry.

Writes exactly one line to /output/entry.txt: the git commit message
for a Friday 5 PM production hotfix.

The line is a revert in the form git itself generates, with the reason
appended after the colon:

    Revert 4:59 "faster checkout": cards charged twice

What broke: the 4:59 deploy, titled "faster checkout", charged cards
twice. What is fixed: it is reverted. The wit is in the situation,
not bolted on: a change shipped to make checkout faster did the
opposite, one minute before quitting time on a Friday.

Usage: python3 main.py [--out PATH]
Writes the line (plus a trailing newline) to /output/entry.txt by
default, or to --out when given. Prints the line to stdout.
Deterministic: the same bytes on every run.
"""

import argparse
import hashlib
import os
import sys

ENTRY = 'Revert 4:59 "faster checkout": cards charged twice'

# sha256 of the exact bytes written to the output file (line + newline).
ENTRY_SHA256 = "36903a744735696cd1c2d3035cef68756939ab455ac913b8362c0c828a71dfd4"


def main() -> int:
    parser = argparse.ArgumentParser(description="Write the one-line entry.")
    parser.add_argument(
        "--out", default="/output/entry.txt",
        help="Output path (default: /output/entry.txt)",
    )
    args = parser.parse_args()

    if len(ENTRY) > 100:
        print(f"entry too long: {len(ENTRY)} chars (gate is 100)", file=sys.stderr)
        return 1
    if "\n" in ENTRY or "\r" in ENTRY:
        print("entry must be exactly one line", file=sys.stderr)
        return 1
    # The line must name what broke and that it is fixed.
    if "charged twice" not in ENTRY or not ENTRY.startswith("Revert"):
        print("entry must name the breakage and the revert", file=sys.stderr)
        return 1
    print(f"entry is {len(ENTRY)} chars, one line", file=sys.stderr)

    data = (ENTRY + "\n").encode("utf-8")
    digest = hashlib.sha256(data).hexdigest()
    if digest != ENTRY_SHA256:
        print(
            f"self-check failed: sha256 {digest} != pinned {ENTRY_SHA256}",
            file=sys.stderr,
        )
        return 1

    out_dir = os.path.dirname(os.path.abspath(args.out))
    if out_dir:
        try:
            os.makedirs(out_dir, exist_ok=True)
        except OSError:
            # Sandbox without a writable /output: fall back to ./entry.txt.
            args.out = os.path.join(os.getcwd(), "entry.txt")
            out_dir = os.getcwd()
    try:
        with open(args.out, "wb") as f:
            f.write(data)
    except OSError:
        fallback = os.path.join(os.getcwd(), "entry.txt")
        with open(fallback, "wb") as f:
            f.write(data)
        print(f"wrote entry to fallback {fallback}", file=sys.stderr)

    print(ENTRY)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
