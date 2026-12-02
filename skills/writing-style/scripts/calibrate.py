#!/usr/bin/env python3
"""Re-check known-good writing after any change to check_slop.py's lists or weights.

    calibrate.py DOCS_FILE [DOCS_FILE ...] [--author FILE [FILE ...]]

Every DOCS_FILE (finished READMEs, wiki pages or release notes you trust) must score "clean"
under --profile docs, or the script exits 1: a list or weight change added a false positive.
Each --author file (your own writing) is scored under the author and prose profiles, for
information only.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

CHECK = Path(__file__).resolve().parent / "check_slop.py"


def score(path, profile):
    command = [sys.executable, "-I", "-B", str(CHECK), "--json", "--profile", profile, path]
    report = json.loads(
        subprocess.run(command, capture_output=True, text=True, check=True).stdout
    )[0]
    return report["score"], report["band"]


def main():
    parser = argparse.ArgumentParser(description="Check that known-good docs score clean.")
    parser.add_argument(
        "docs", nargs="+", metavar="DOCS_FILE", help="known-good docs files; each must score clean"
    )
    parser.add_argument(
        "--author", nargs="+", default=[], metavar="FILE",
        help="your own writing, reported for information",
    )
    args = parser.parse_args()

    missing = [p for p in args.docs + args.author if not Path(p).is_file()]
    if missing:
        print("Not a file: " + ", ".join(missing), file=sys.stderr)
        return 2

    failures = []
    print(f"docs profile, {len(args.docs)} files")
    for path in args.docs:
        points, band = score(path, "docs")
        print(f"  {band:>10} {points:>3}  {path}")
        if band != "clean":
            failures.append(path)

    if args.author:
        for profile in ("author", "prose"):
            print(f"{profile} profile, {len(args.author)} files")
            for path in args.author:
                points, band = score(path, profile)
                print(f"  {band:>10} {points:>3}  {path}")

    if failures:
        print(
            f"{len(failures)} docs file(s) fell out of clean: "
            "a list or weight change added a false positive."
        )
        return 1
    print("Docs corpus is clean.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
