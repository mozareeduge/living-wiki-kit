#!/usr/bin/env python3
"""The owner said something in the wiki is wrong: capture his words, fix it in place (1.6.0, OM-938).

  python scripts/wiki_correct.py --words "the year is wrong, it is 2021" --target tw-claim-concert-year \
      --replace 2019 --with 2021 --model ... --provider ... --effort ... --host ... --harness ...
  --find "wrong text"   instead of --target: the one record containing it (refused if 0 or >1 match)
  --set field=value     change a frontmatter field too (repeatable)
  --touch commented|modified|accepted   his comment / his own edit / his approval (default corrected)

His words become a NEW original (_originals/owner-words/<sha>.txt) + author-confirmation source record;
the derived record changes (never _originals/), keeps the old wording as "superseded wording", gets
owner_touch + _at + _ref; CORRECTIONS.jsonl goes open -> fixed with the commit; ledger row; reindex.
Exit 0 fixed; 2 left open with a reason (record unchanged) or refused with candidates.
"""
from __future__ import annotations
import argparse, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _bb_cli import add_stamp, stamp  # noqa: E402
from gov_kernel.blackbox import OWNER_TOUCH, BlackBoxError, correct  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=str(pathlib.Path(__file__).resolve().parents[1]))
    ap.add_argument("--words", required=True, help="his words, verbatim")
    ap.add_argument("--target")
    ap.add_argument("--find")
    ap.add_argument("--replace")
    ap.add_argument("--with", dest="with_")
    ap.add_argument("--set", action="append", default=[])
    ap.add_argument("--touch", default="corrected", choices=OWNER_TOUCH[1:])
    ap.add_argument("--no-qmd", action="store_true")
    add_stamp(ap)
    a = ap.parse_args(argv)
    if a.replace is not None and a.with_ is None:
        ap.error("--replace needs --with")
    try:
        out = correct(pathlib.Path(a.repo).resolve(), words=a.words, stamp=stamp(a), target=a.target,
                      find=a.find, replace=a.replace, with_=a.with_,
                      set_values=dict(s.split("=", 1) for s in a.set) or None,
                      touch=a.touch, qmd=not a.no_qmd)
    except (BlackBoxError, ValueError) as exc:
        out = {"ok": False, "error": str(exc)}
    print(json.dumps(out, ensure_ascii=False, indent=2, default=str))
    return 0 if out.get("ok") else 2


if __name__ == "__main__":
    raise SystemExit(main())
