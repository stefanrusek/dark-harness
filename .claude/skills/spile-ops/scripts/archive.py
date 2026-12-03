#!/usr/bin/env python3
"""Archive closed tickets into tracking/archive/ (Spile 0.4.0).

Usage:
  archive.py DH-0008 [DH-0009 ...]   archive specific closed tickets
  archive.py --all                   archive every closed ticket still in tracking/

Only `status: closed` tickets are archived; others are skipped with a warning.
Archived tickets never move back out. Regenerates the view afterward.
"""
import argparse
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import ARCHIVE_DIR, TRACKING_DIR, archive_ticket, get_field, list_tickets, resolve_ticket_path, split_front_matter


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ticket_ids", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--no-regen", action="store_true")
    args = ap.parse_args()
    if not args.ticket_ids and not args.all:
        ap.error("give ticket IDs or --all")

    if args.all:
        paths = [p for p, fm, _ in list_tickets()
                 if get_field(fm, "status") == "closed" and os.path.dirname(p) == TRACKING_DIR]
    else:
        paths = [resolve_ticket_path(t) for t in args.ticket_ids]

    moved = 0
    for path in paths:
        with open(path, encoding="utf-8") as f:
            fm, _ = split_front_matter(f.read())
        if get_field(fm, "status") != "closed":
            print(f"warning: skipping {os.path.basename(path)} (status is not closed)", file=sys.stderr)
            continue
        if os.path.dirname(path) == ARCHIVE_DIR:
            continue
        archive_ticket(path)
        moved += 1
    print(f"archived {moved} ticket(s)")

    if not args.no_regen:
        subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "regen_view.py")], check=True)


if __name__ == "__main__":
    main()
