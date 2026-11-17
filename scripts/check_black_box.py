#!/usr/bin/env python3
"""Black-box wiki gate (kit 1.6.0): owner_touch values, corrections register, unlanded branches.

Errors: owner_touch outside none|commented|corrected|modified|accepted; a touch without
owner_touch_at/owner_touch_ref; a ref that does not resolve; a fixed correction whose record is gone.
Warnings: records not yet migrated; open intake/branch/correction rows; branches not on main.
Exit 1 on any error. Registered in 00-system/configuration/validators.json (check_id black_box).
"""
from __future__ import annotations
import argparse, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from gov_kernel.blackbox import check  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default="."); ap.add_argument("--format", choices=["text", "json"], default="text")
    a = ap.parse_args(argv)
    out = check(pathlib.Path(a.repo).resolve())
    if a.format == "json":
        print(json.dumps([{"severity": s, "message": m} for s, m in out], ensure_ascii=False, indent=2))
    else:
        for s, m in out:
            print(f"{'ERROR' if s == 'error' else 'WARNING'}: {m}")
        print(f"black-box: {sum(s == 'error' for s, _ in out)} error(s), {sum(s == 'warning' for s, _ in out)} warning(s)")
    return 1 if any(s == "error" for s, _ in out) else 0


if __name__ == "__main__":
    raise SystemExit(main())
