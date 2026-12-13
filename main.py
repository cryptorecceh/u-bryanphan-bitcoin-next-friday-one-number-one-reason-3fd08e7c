#!/usr/bin/env python3
"""Bitcoin Next Friday: One Number, One Reason.

Writes one line (1-160 characters) to entry.txt: a single exact
Bitcoin USD price for Friday, Dec 18, 2026, plus the one reason
behind it. Pure Python standard library; no network, no input files.

Grounding at build time (13 Dec 2026, ~00:53 UTC): BTC spot was
$47,752.95 (Binance BTC/USDT via Finnhub), up about 11% in seven
days after a fall toward $41,000-$42,843 earlier in December.
U.S. spot Bitcoin ETFs took in $570.9M in the week ended Dec 11,
snapping a six-week, $7.78B outflow streak -- but Fidelity's FBTC
alone took in about $606.1M, more than all twelve funds netted
together, and FBTC then sold a combined $162.6M on Thursday and
Friday after the Federal Reserve raised rates on Dec 9 (The Block,
analysis of SoSoValue data, published Dec 12). The other eleven
funds netted -$35M between them ($571M - $606M), so the celebrated
return of the ETF bid rests on one fund that was already trimming.
The call prices that concentration: $46,385 is about 2.9% below
spot, just under the Dec 10 intraday low of $46,693 and well above
the early-December washout, a fade of a one-buyer bid rather than
a collapse call. Revision 2: the first draft called $46,720 with
the same flow read; a public entry title already used that number
and another the FBTC angle, so the number and the arithmetic moved.
"""
import argparse
import os
import re
import sys

ENTRY = (
    "Bitcoin closes Friday, Dec 18 at $46,385: FBTC's +$606M hid "
    "the other eleven funds' -$35M, and FBTC sold $163M "
    "Thursday-Friday after the Fed hike."
)
MAX_CHARS = 160
HEDGES = ("maybe", "probably", "might", "could", "perhaps", "possibly")


def validate(text):
    """Return a list of problems with a candidate entry line."""
    problems = []
    if not isinstance(text, str):
        return ["entry is not text"]
    if not text.strip():
        problems.append("entry is empty or only whitespace")
    if len(text) > MAX_CHARS:
        problems.append(f"entry is {len(text)} characters, over {MAX_CHARS}")
    if "\n" in text or "\r" in text:
        problems.append("entry contains a line break")
    if text != text.strip():
        problems.append("entry has leading or trailing whitespace")
    if not re.search(r"\$\d{2},\d{3}\b", text):
        problems.append("entry names no exact five-figure dollar price")
    if re.search(r"\$\d{2},\d{3}\s*[-–]\s*\$?\d{2},\d{3}", text):
        problems.append("entry gives a price range, not one number")
    if "Dec 18" not in text:
        problems.append("entry does not date the call to Friday, Dec 18")
    lowered = text.lower()
    for hedge in HEDGES:
        if re.search(rf"\b{hedge}\b", lowered):
            problems.append(f"entry hedges with {hedge!r}")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("entry is not encodable as UTF-8")
    return problems


def write_entry(out_dir):
    problems = validate(ENTRY)
    if problems:
        raise ValueError("; ".join(problems))
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(ENTRY)
    with open(path, encoding="utf-8") as handle:
        written = handle.read()
    if written != ENTRY:
        raise IOError("read-back does not match the entry line")
    return path


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Write the one-line Bitcoin Friday price call.")
    parser.add_argument("--check", action="store_true",
                        help="validate the line and print it, write nothing")
    parser.add_argument("--out-dir", default="/output",
                        help="directory for entry.txt (default /output)")
    args = parser.parse_args(argv)
    problems = validate(ENTRY)
    if problems:
        print("CHECK FAILED: " + "; ".join(problems), file=sys.stderr)
        return 1
    if args.check:
        print(f"CHECK OK: {len(ENTRY)} characters, "
              f"{len(ENTRY.encode('utf-8'))} bytes")
        print(ENTRY)
        return 0
    if os.path.isfile(args.out_dir):
        print(f"ERROR: --out-dir {args.out_dir} is a file", file=sys.stderr)
        return 2
    try:
        path = write_entry(args.out_dir)
    except (OSError, ValueError) as err:
        print(f"ERROR: {err}", file=sys.stderr)
        return 2
    print(f"WROTE {path} ({len(ENTRY)} characters)")
    print(ENTRY)
    return 0


if __name__ == "__main__":
    sys.exit(main())
