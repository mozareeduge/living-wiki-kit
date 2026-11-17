#!/usr/bin/env python3
"""Move an existing wiki instance to black-box 1.6.0 (dry run by default: writes nothing).

  python scripts/migrate_black_box.py --repo <instance>
  python scripts/migrate_black_box.py --repo <instance> --apply ...stamp...
  python scripts/migrate_black_box.py --repo <instance> --apply --land ...stamp...

Report: records without owner_touch, legacy touches missing _at/_ref, invalid values, current
branch, uncommitted paths, branches with work not on main, proposals (now candidate material).
--apply: backfill owner_touch: none (never infers accepted); complete legacy touches
(_at = updated, _ref = legacy:pre-1.6); create CORRECTIONS.jsonl; register check_black_box in
validators.json; ledger audit row; commit.
--land: also rescue-commit uncommitted work, switch to main and merge each branch that merges
cleanly and passes validators (others listed with the reason). Nothing discarded; originals untouched.
"""
from __future__ import annotations
import argparse, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _bb_cli import add_stamp, stamp  # noqa: E402
from gov_kernel.blackbox import migrate  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--land", action="store_true")
    add_stamp(ap, required=False)
    a = ap.parse_args(argv)
    if a.apply and not all([a.model, a.provider, a.effort, a.host, a.harness]):
        ap.error("--apply needs the stamp: --model --provider --effort --host --harness")
    rep = migrate(pathlib.Path(a.repo).resolve(), apply=a.apply, land_branches=a.land,
                  stamp=stamp(a) if a.apply else None)
    print(json.dumps(rep, ensure_ascii=False, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
