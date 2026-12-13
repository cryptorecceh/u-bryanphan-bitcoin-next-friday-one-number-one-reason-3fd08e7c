#!/usr/bin/env python3
"""Negative and boundary tests for main.validate / main.write_entry.

Run: python3 -P -s test_negative.py   (exit 0 only if all pass)
"""
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import main  # noqa: E402

passed = 0
failed = 0


def check(name, condition):
    global passed, failed
    if condition:
        passed += 1
        print(f"PASS {name}")
    else:
        failed += 1
        print(f"FAIL {name}")


good = main.ENTRY
check("entry itself validates", main.validate(good) == [])
check("entry within 160 chars", 1 <= len(good) <= 160)
check("entry is one line", "\n" not in good and "\r" not in good)

check("empty rejected", bool(main.validate("")))
check("whitespace-only rejected", bool(main.validate("   \t ")))
check("161 chars rejected", bool(main.validate("x" * 161)))
check("newline rejected", bool(main.validate(good + "\nsecond line")))
check("carriage return rejected", bool(main.validate(good + "\r")))
check("leading space rejected", bool(main.validate(" " + good)))
check("trailing space rejected", bool(main.validate(good + " ")))
check("no price rejected",
      bool(main.validate("Bitcoin rises Friday, Dec 18 on ETF flows.")))
check("range price rejected",
      bool(main.validate("Bitcoin $46,000-$48,000 Friday, Dec 18.")))
check("undated rejected",
      bool(main.validate("Bitcoin closes at $46,720 on ETF flows.")))
for hedge in ("maybe", "probably", "might", "could", "perhaps", "possibly"):
    check(f"hedge {hedge!r} rejected",
          bool(main.validate(good.replace("closes", f"{hedge} closes"))))
check("None rejected", bool(main.validate(None)))
check("int rejected", bool(main.validate(46720)))
check("bytes rejected", bool(main.validate(good.encode())))
check("lone surrogate rejected", bool(main.validate(good + "\ud800")))

with tempfile.TemporaryDirectory() as tmp:
    first = os.path.join(tmp, "a")
    second = os.path.join(tmp, "b")
    p1 = main.write_entry(first)
    p2 = main.write_entry(second)
    b1 = open(p1, "rb").read()
    b2 = open(p2, "rb").read()
    check("two writes byte-identical", b1 == b2)
    check("written bytes are the entry, no trailing newline",
          b1 == good.encode("utf-8"))
    check("nested out-dir created",
          os.path.isfile(main.write_entry(os.path.join(tmp, "x", "y"))))

here = os.path.dirname(os.path.abspath(__file__))
run = subprocess.run([sys.executable, "-P", "-s",
                      os.path.join(here, "main.py"), "--check"],
                     capture_output=True, text=True)
check("--check exits 0", run.returncode == 0 and "CHECK OK" in run.stdout)
run = subprocess.run([sys.executable, "-P", "-s",
                      os.path.join(here, "main.py"), "--bogus-flag"],
                     capture_output=True, text=True)
check("unknown flag exits nonzero", run.returncode != 0)
run = subprocess.run([sys.executable, "-P", "-s",
                      os.path.join(here, "main.py"), "--out-dir"],
                     capture_output=True, text=True)
check("--out-dir without value exits nonzero", run.returncode != 0)
with tempfile.NamedTemporaryFile() as fh:
    run = subprocess.run([sys.executable, "-P", "-s",
                          os.path.join(here, "main.py"),
                          "--out-dir", fh.name],
                         capture_output=True, text=True)
    check("--out-dir is a file exits nonzero", run.returncode != 0)

print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
