"""Black-box wikis (kit 1.6.0, OM-938/939, mission M-113 U1).

Each test is one promise from docs/black-box/REALITY.json, run in a fresh
throwaway instance copied from this kit:
  N1 material he gives is live on main in the same run, no owner action
  N2 every record says whether he touched it (owner_touch), validated
  N3 every answer names ids that walk to the verbatim original + sha256
  N4 "X is wrong, it is Y" is captured verbatim and fixed in place
  N5 originals never change; a correction that contradicts an original keeps both
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import shutil
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

from gov_kernel import blackbox as bb  # noqa: E402
from gov_kernel.changes import annotate_hits, trace  # noqa: E402
from gov_kernel.frontmatter import load_markdown_frontmatter  # noqa: E402
from gov_kernel.retrieval import build_index, search_fts  # noqa: E402

STAMP = {"model": "claude-opus-5-5", "provider": "anthropic", "effort": "medium",
         "host": "test", "harness": "pytest"}
FAST = False  # full_gate=False: black-box gate only; the first e2e test runs the full governance gate
SKIP = shutil.ignore_patterns(".git", "_search", "__pycache__", ".pytest_cache", "node_modules",
                              ".maws", ".mission-evidence", "_exports", "_audits")


def _git(root: pathlib.Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout.strip()


@pytest.fixture(scope="module")
def template(tmp_path_factory: pytest.TempPathFactory) -> pathlib.Path:
    t = tmp_path_factory.mktemp("bbtemplate") / "wiki"
    shutil.copytree(REPO, t, ignore=SKIP)
    (t / "00-system/registers/INSTANCE.json").write_text(
        json.dumps({"record_prefix": "tw"}), encoding="utf-8")
    _git(t, "init", "-q", "-b", "main")
    _git(t, "config", "user.email", "t@example.invalid"); _git(t, "config", "user.name", "test")
    _git(t, "config", "core.autocrlf", "false")
    _git(t, "add", "-A"); _git(t, "commit", "-qm", "fresh instance")
    return t


@pytest.fixture()
def wiki(template: pathlib.Path, tmp_path: pathlib.Path) -> pathlib.Path:
    w = tmp_path / "wiki"
    shutil.copytree(template, w)
    return w


def _originals_hashes(root: pathlib.Path) -> dict[str, str]:
    base = root / "_originals"
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in base.rglob("*") if p.is_file()} if base.exists() else {}


def _given(tmp_path: pathlib.Path) -> pathlib.Path:
    f = tmp_path / "given" / "concert-notes.md"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("# Concert notes\n\nThe Nightjar concert was held in 2019 in Tehran.\n", encoding="utf-8")
    return f


def _search(root: pathlib.Path, q: str, profile: str = "provenance") -> list[dict]:
    db = root / "_search" / "t.db"
    if db.exists():
        db.unlink()
    build_index(root, db)
    return search_fts(root, db, q, profile, 10).get("results") or []


def test_intake_is_live_on_main_with_owner_touch_none_and_traceable(wiki, tmp_path):
    rec = bb.intake_live(wiki, _given(tmp_path), stamp=STAMP, qmd=False, full_gate=True)
    assert rec["ok"], rec
    assert rec["branch"] == "main" and rec["commit"]
    assert _git(wiki, "status", "--porcelain") == ""                       # N1 nothing pending
    fm, _ = load_markdown_frontmatter(wiki / rec["record_path"])
    assert fm["owner_touch"] == "none"                                      # N2
    hits = annotate_hits(wiki, _search(wiki, "Concert"))
    ids = {h.get("record_id") for h in hits}
    assert rec["record_id"] in ids                                          # N1 searchable
    hit = next(h for h in hits if h.get("record_id") == rec["record_id"])
    assert hit["trace_ref"] == rec["record_id"]                             # N3 answer names its id
    t = trace(wiki, hit["trace_ref"])
    src = t["sources"][0]
    assert src["verbatim"][0]["state"] == "verified"
    assert src["verbatim"][0]["path"] == rec["original_path"]
    assert src["locator"]["extracted_text"]
    assert t["record"]["owner_touch"] == "none"
    assert t["route"][-1] == rec["original_path"]


def test_correction_is_captured_verbatim_fixed_in_place_and_keeps_original(wiki, tmp_path):
    rec = bb.intake_live(wiki, _given(tmp_path), stamp=STAMP, qmd=False, full_gate=FAST)
    claim = wiki / "05-claims/concert-year.md"
    claim.parent.mkdir(parents=True, exist_ok=True)
    claim.write_text("---\nid: tw-claim-concert-year\ntype: claim-object\ntitle: Concert year\n"
                     f"status: active\nowner_touch: none\nsupporting_sources:\n- {rec['record_id']}\n---\n"
                     "The Nightjar concert took place in 2019.\n", encoding="utf-8")
    _git(wiki, "add", "-A"); _git(wiki, "commit", "-qm", "agent synthesis")
    before = _originals_hashes(wiki)
    words = "The year is wrong, it is 2021 — I moved it."
    out = bb.correct(wiki, words=words, target="tw-claim-concert-year", replace="2019", with_="2021",
                     stamp=STAMP, qmd=False, full_gate=FAST)
    assert out["ok"] and out["state"] == "fixed", out
    fm, body = load_markdown_frontmatter(claim)
    assert "took place in 2021" in body                                     # N4 fixed in place
    assert "superseded wording" in body and "2019" in body                 # old reading visible
    assert fm["owner_touch"] == "corrected" and fm["owner_touch_ref"] == out["words_source_id"]
    assert str(fm["owner_touch_at"])
    after = _originals_hashes(wiki)
    assert {k: v for k, v in after.items() if k in before} == before       # N5 no original changed
    new = set(after) - set(before)
    assert len(new) == 1
    assert (wiki / new.pop()).read_bytes() == words.encode("utf-8")         # his words verbatim
    rows = [json.loads(x) for x in (wiki / bb.CORRECTIONS_REL).read_text(encoding="utf-8").splitlines() if x.strip()]
    mine = [r for r in rows if r["correction_id"] == out["correction_id"]]
    assert [r["state"] for r in mine] == ["open", "fixed"] and mine[-1]["commit"]
    assert _git(wiki, "status", "--porcelain") == ""
    t = trace(wiki, "tw-claim-concert-year")                                 # boundary: both visible
    srcs = {s["id"] for s in t["sources"]}
    assert rec["record_id"] in srcs and out["words_source_id"] in srcs
    hits = _search(wiki, "2021", profile="canonical")
    assert any(h.get("record_id") == "tw-claim-concert-year" for h in hits)  # next answer reflects it
    assert not [p for p in bb.check(wiki) if p[0] == "error"]


def test_correction_that_cannot_apply_stays_open_with_reason(wiki, tmp_path):
    bb.intake_live(wiki, _given(tmp_path), stamp=STAMP, qmd=False, full_gate=FAST)
    claim = wiki / "05-claims/c.md"; claim.parent.mkdir(parents=True, exist_ok=True)
    claim.write_text("---\nid: tw-claim-c\ntype: claim-object\ntitle: C\nowner_touch: none\n---\nNothing here.\n",
                     encoding="utf-8")
    _git(wiki, "add", "-A"); _git(wiki, "commit", "-qm", "c")
    out = bb.correct(wiki, words="it says 1999, wrong", target="tw-claim-c", replace="1999", with_="2000",
                     stamp=STAMP, qmd=False, full_gate=FAST)
    assert not out["ok"] and out["state"] == "open" and out["reason"]
    assert "Nothing here." in claim.read_text(encoding="utf-8")


def test_ambiguous_find_is_refused_with_candidates(wiki):
    for n in ("a", "b"):
        p = wiki / f"05-claims/{n}.md"; p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f"---\nid: tw-claim-{n}\ntype: claim-object\ntitle: {n}\nowner_touch: none\n---\nRed door.\n",
                     encoding="utf-8")
    out = bb.correct(wiki, words="the door is blue", find="Red door", replace="Red", with_="Blue",
                     stamp=STAMP, qmd=False, full_gate=FAST)
    assert not out["ok"] and sorted(out["candidates"]) == ["tw-claim-a", "tw-claim-b"]


def test_validator_rejects_bad_owner_touch(wiki):
    p = wiki / "05-claims/bad.md"; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("---\nid: tw-claim-bad\ntype: claim-object\ntitle: Bad\nowner_touch: maybe\n---\nx\n", encoding="utf-8")
    q = wiki / "05-claims/half.md"
    q.write_text("---\nid: tw-claim-half\ntype: claim-object\ntitle: Half\nowner_touch: accepted\n---\nx\n", encoding="utf-8")
    errs = [m for s, m in bb.check(wiki) if s == "error"]
    assert any("tw-claim-bad" in m or "bad.md" in m for m in errs)
    assert any("half.md" in m for m in errs)


def test_side_branch_checkout_is_landed_not_parked(wiki, tmp_path):
    _git(wiki, "switch", "-q", "-c", "intake/old-run")
    (wiki / "04-notes").mkdir(exist_ok=True)
    (wiki / "04-notes/old.md").write_text("---\nid: tw-note-old\ntype: note\ntitle: Old\n---\nold run\n", encoding="utf-8")
    _git(wiki, "add", "-A"); _git(wiki, "commit", "-qm", "parked intake")
    (wiki / "04-notes/dirty.md").write_text("---\nid: tw-note-dirty\ntype: note\ntitle: Dirty\n---\nunsaved\n", encoding="utf-8")
    rec = bb.intake_live(wiki, _given(tmp_path), stamp=STAMP, qmd=False, full_gate=FAST)
    assert rec["ok"] and rec["searchable"] is True, rec
    assert _git(wiki, "branch", "--show-current") == "main"
    assert (wiki / "04-notes/old.md").exists() and (wiki / "04-notes/dirty.md").exists()
    assert (wiki / rec["record_path"]).exists()
    assert _git(wiki, "status", "--porcelain") == ""
    assert _git(wiki, "rev-list", "--count", "main..intake/old-run") == "0"


def test_migration_dry_run_writes_nothing_and_apply_backfills_none(wiki):
    p = wiki / "03-objects/thing.md"; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("---\nid: tw-obj-thing\ntype: object\ntitle: Thing\n---\nA thing.\n", encoding="utf-8")
    _git(wiki, "add", "-A"); _git(wiki, "commit", "-qm", "old record")
    head = _git(wiki, "rev-parse", "HEAD")
    rep = bb.migrate(wiki, apply=False)
    assert rep["backfill"] >= 1 and _git(wiki, "status", "--porcelain") == "" and _git(wiki, "rev-parse", "HEAD") == head
    rep = bb.migrate(wiki, apply=True, stamp=STAMP, full_gate=False)
    fm, body = load_markdown_frontmatter(p)
    assert fm["owner_touch"] == "none" and body.strip() == "A thing."
    assert (wiki / bb.CORRECTIONS_REL).exists()
    assert _git(wiki, "status", "--porcelain") == ""
