#!/usr/bin/env python3
"""Give the wiki a file: it is live on main in the same run (black-box 1.6.0, OM-938).

  python scripts/wiki_intake_live.py FILE [FILE ...] --model M --provider P --effort E --host H --harness X
  python scripts/wiki_intake_live.py --inbox ...stamp...      # every file in 01-inbox/drop/

Original frozen + sha256 -> source record (owner_touch: none) -> validators -> one commit on main
-> ledger row -> reindex. A checkout on another branch is landed first (uncommitted work
rescue-committed, branch merged when validators pass). One JSON receipt per file: record_id,
original_path, sha256, commit, searchable. Exit 0 all live, 2 if any stayed open (reason given).
"""
from __future__ import annotations
import argparse, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _bb_cli import add_stamp, stamp  # noqa: E402
from gov_kernel.blackbox import BlackBoxError, intake_live  # noqa: E402
from gov_kernel.ingest import IngestError  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--inbox", action="store_true")
    ap.add_argument("--repo", default=str(pathlib.Path(__file__).resolve().parents[1]))
    ap.add_argument("--title")
    ap.add_argument("--no-qmd", action="store_true")
    add_stamp(ap)
    a = ap.parse_args(argv)
    root = pathlib.Path(a.repo).resolve()
    files = [pathlib.Path(f) for f in a.files]
    if a.inbox:
        files += sorted(p for p in (root / "01-inbox/drop").glob("*") if p.is_file())
    if not files:
        ap.error("give FILE(s) or --inbox")
    bad = 0
    for f in files:
        try:
            out = intake_live(root, f, stamp=stamp(a), title=a.title, qmd=not a.no_qmd)
        except (BlackBoxError, IngestError, ValueError) as exc:
            out = {"ok": False, "file": str(f), "error": str(exc)}
        bad += not out.get("ok")
        print(json.dumps(out, ensure_ascii=False, default=str))
    return 2 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
