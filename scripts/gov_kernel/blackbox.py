"""Black-box wikis (kit 1.6.0; owner OM-938/939, mission M-113).

His material goes straight into the live wiki (main), every record says whether
he touched it (`owner_touch`), every answer can be walked back to the verbatim
original, and his "this is wrong, it is Y" is captured verbatim and fixed in
place by the wiki process. Nothing here waits for his approval; his words are
added evidence (author confirmation), never a gate.

Invariants kept: `_originals/` is never edited (his words enter as a NEW
original), registers are append-only, every change is stamped (OM-888 ledger)
and committed, validators decide what reaches main.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
from typing import Any

from .changes import append_change, check_stamp
from .common import git
from .frontmatter import load_markdown_frontmatter

OWNER_TOUCH = ("none", "commented", "corrected", "modified", "accepted")
CORRECTIONS_REL = "00-system/registers/CORRECTIONS.jsonl"
WORDS_DIR = "_originals/owner-words"
RECORD_DIRS = ("02-sources/records", "03-objects", "05-claims")
TOUCHED_TYPES = {"source-record", "object", "object-record", "claim-object", "claim"}
EDITABLE_DIRS = ("03-objects", "04-notes", "05-claims", "06-relations", "07-genesis", "09-indexes", "02-sources/records")
LIVE_BRANCHES = ("main", "master")


class BlackBoxError(ValueError):
    def __init__(self, code: str, message: str):
        super().__init__(f"{code}: {message}")
        self.code = code


def _today() -> str:
    return _dt.date.today().isoformat()


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


# ------------------------------------------------------------ frontmatter edits (line-level, keeps the rest byte-identical)

def _split(text: str) -> tuple[list[str], str]:
    if not text.startswith("---\n"):
        raise BlackBoxError("E_NO_FRONTMATTER", "record has no YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end < 0:
        raise BlackBoxError("E_NO_FRONTMATTER", "frontmatter is not closed")
    return text[4:end].split("\n"), text[end + 5:]


def _join(lines: list[str], body: str) -> str:
    return "---\n" + "\n".join(lines) + "\n---\n" + body


def set_fields(text: str, values: dict[str, str]) -> str:
    lines, body = _split(text.replace("\r\n", "\n"))
    for key, val in values.items():
        pat = re.compile(rf"^{re.escape(key)}:")
        line = f"{key}: {val}"
        for i, ln in enumerate(lines):
            if pat.match(ln):
                j = i + 1  # drop an old block value (list / nested) under this key
                while j < len(lines) and (lines[j].startswith(" ") or lines[j].startswith("- ")):
                    j += 1
                lines[i:j] = [line]
                break
        else:
            lines.append(line)
    return _join(lines, body)


def append_list_item(text: str, keys: tuple[str, ...], item: str) -> str:
    lines, body = _split(text.replace("\r\n", "\n"))
    for key in keys:
        for i, ln in enumerate(lines):
            if ln.startswith(f"{key}:"):
                if ln.strip() in (f"{key}:", f"{key}: []"):
                    j = i + 1
                    while j < len(lines) and lines[j].startswith("- "):
                        j += 1
                    lines[i:j] = [f"{key}:"] + lines[i + 1:j] + [f"- {item}"]
                    return _join(lines, body)
                return _join(lines, body)  # inline scalar/list: leave as is, trace still sees Owner corrections links
    lines += [f"{keys[0]}:", f"- {item}"]
    return _join(lines, body)


# ------------------------------------------------------------ helpers

def _prefix(root: pathlib.Path) -> str:
    from .ingest import get_instance_prefix
    try:
        return get_instance_prefix(root)
    except Exception:  # noqa: BLE001
        return "wiki"


def _branch(root: pathlib.Path) -> str:
    return git(root, "branch", "--show-current", check=False)


def _live_branch(root: pathlib.Path) -> str | None:
    have = set(git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads", check=False).split())
    return next((b for b in LIVE_BRANCHES if b in have), None)


def _dirty(root: pathlib.Path) -> list[str]:
    return [ln for ln in git(root, "status", "--porcelain", check=False).splitlines() if ln.strip()]


def _commit(root: pathlib.Path, message: str, paths: list[str] | None = None) -> str:
    if paths:
        git(root, "add", "--", *[p for p in paths if (root / p).exists()])
    else:
        git(root, "add", "-A")
    if not git(root, "diff", "--cached", "--name-only", check=False):
        return git(root, "rev-parse", "HEAD")
    git(root, "commit", "-q", "-m", message)
    return git(root, "rev-parse", "HEAD")


def _stamp_line(stamp: dict[str, str]) -> str:
    return "Stamp: " + " ".join(f"{k}={stamp[k]}" for k in ("model", "provider", "effort", "host", "harness"))


def validate(root: pathlib.Path, full: bool = True) -> list[str]:
    """Error messages from the instance's own governance gate plus the black-box check."""
    errs = [m for s, m in check(root, branches=False) if s == "error"]
    cfg = root / "00-system/configuration/validators.json"
    if full and cfg.exists():
        from .runner import run_validator_commands
        findings, _ = run_validator_commands(root, cfg)
        errs += [f"{f.check_id}: {f.message}" for f in findings if f.severity == "error"
                 and f.check_id != "black_box"]
    return errs


def reindex(root: pathlib.Path, qmd: bool = True) -> str:
    """Drop the portable FTS index (rebuilt on the next search) and run a scoped qmd update."""
    for db in (root / "_search").glob("*.db") if (root / "_search").exists() else []:
        try:
            db.unlink()
        except OSError:
            pass
    if not qmd:
        return "fts-reset; qmd skipped (asked)"
    exe, script = shutil.which("node"), root / "scripts/qmd_scoped_update.mjs"
    if not (exe and shutil.which("qmd") and script.exists()):
        return "fts-reset; qmd skipped (qmd not installed)"
    cp = subprocess.run([exe, str(script)], cwd=root, capture_output=True, text=True, encoding="utf-8",
                        errors="replace", timeout=900)
    return "fts-reset; qmd updated" if cp.returncode == 0 else f"fts-reset; qmd failed: {cp.stderr.strip()[:200]}"


def _append_jsonl(root: pathlib.Path, rel: str, row: dict[str, Any]) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def read_corrections(root: pathlib.Path) -> list[dict[str, Any]]:
    p = root / CORRECTIONS_REL
    if not p.exists():
        return []
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


# ------------------------------------------------------------ landing (never park)

def land(root: pathlib.Path, stamp: dict[str, str], full_gate: bool = True) -> dict[str, Any]:
    """Bring the checkout onto the live branch: rescue-commit dirty paths, switch, merge the
    side branch when it merges cleanly and validators pass. Never discards anything."""
    live = _live_branch(root)
    if live is None:
        raise BlackBoxError("E_NOT_LIVE", "repository has no main/master branch")
    side = _branch(root)
    out: dict[str, Any] = {"live": live, "from": side, "rescued": False, "merged": None, "open": []}
    if side == live:
        if _dirty(root):
            _commit(root, f"black-box: rescue uncommitted work on {live}\n\n{_stamp_line(stamp)}")
            out["rescued"] = True
        return out
    if _dirty(root):
        _commit(root, f"black-box: rescue uncommitted work on {side} before landing\n\n{_stamp_line(stamp)}")
        out["rescued"] = True
    git(root, "switch", "-q", live)
    if not side:
        return out
    cp = subprocess.run(["git", "merge", "--no-ff", "--no-commit", side], cwd=root, capture_output=True, text=True)
    errs = [] if cp.returncode == 0 else [cp.stdout.strip() or cp.stderr.strip() or "merge conflict"]
    if not errs:
        errs = validate(root, full_gate)
    if errs:
        subprocess.run(["git", "merge", "--abort"], cwd=root, capture_output=True)
        out["merged"] = False
        out["open"].append(f"branch {side} not merged: {errs[0][:300]}")
        _append_jsonl(root, CORRECTIONS_REL, {"at": _now(), "kind": "unmerged-branch", "state": "open",
                                              "correction_id": f"cor-branch-{hashlib.sha256(side.encode()).hexdigest()[:10]}",
                                              "target": side, "reason": errs[0][:500]})
        _commit(root, f"black-box: branch {side} could not land (open row)\n\n{_stamp_line(stamp)}", [CORRECTIONS_REL])
    else:
        git(root, "commit", "-q", "-m", f"black-box: land {side} into {live}\n\n{_stamp_line(stamp)}")
        out["merged"] = True
    return out


# ------------------------------------------------------------ N1 live intake

def intake_live(root: pathlib.Path, file: pathlib.Path | str, *, stamp: dict[str, Any], title: str | None = None,
                qmd: bool = True, full_gate: bool = True) -> dict[str, Any]:
    root = pathlib.Path(root).resolve()
    stamp = check_stamp(stamp)
    landing = land(root, stamp, full_gate)
    from .ingest import find_existing_original, ingest_file
    src = pathlib.Path(file).resolve()
    digest = hashlib.sha256(src.read_bytes()).hexdigest()
    receipt = ingest_file(src, root=root, title=title, auto_commit=False)
    found = find_existing_original(root, digest) or {}
    rid = receipt.get("record_id") or found.get("record_id")
    rec_rel = next((p.relative_to(root).as_posix() for p in (root / "02-sources/records").rglob("*.md")
                    if p.stem == rid or p.stem.startswith(f"{rid}--")), f"02-sources/records/{rid}.md")
    rec_path = root / rec_rel
    if rec_path.exists() and "owner_touch:" not in rec_path.read_text(encoding="utf-8"):
        rec_path.write_text(set_fields(rec_path.read_text(encoding="utf-8"), {"owner_touch": "none"}),
                            encoding="utf-8", newline="\n")
    errs = validate(root, full_gate)
    base = {"record_id": rid, "record_path": rec_rel, "original_path": found.get("original_path"),
            "sha256": digest, "owner_touch": "none", "landing": landing, "duplicate": bool(receipt.get("duplicate"))}
    if errs:
        drop = root / "01-inbox/drop"
        drop.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, drop / src.name)
        subprocess.run(["git", "stash", "push", "-q", "-u", "-m", f"black-box failed intake {rid}"], cwd=root,
                       capture_output=True)
        shutil.copy2(src, drop / src.name)
        _append_jsonl(root, CORRECTIONS_REL, {"at": _now(), "kind": "intake-failure", "state": "open",
                                              "correction_id": f"cor-intake-{digest[:12]}", "target": src.name,
                                              "reason": errs[0][:500]})
        _commit(root, f"black-box: intake of {src.name} failed validators (open row; bytes kept in 01-inbox/drop)\n\n"
                      f"{_stamp_line(stamp)}")
        return {**base, "ok": False, "state": "open", "reason": errs, "searchable": False,
                "branch": _branch(root), "commit": None}
    row = append_change(root, action="intake", targets=[rid], stamp=stamp, level="L1",
                        reason=f"black-box live intake of {src.name}",
                        sources=[{"path": found.get("original_path"), "sha256": digest}])
    commit = _commit(root, f"intake (live): {src.name} -> {rid}\n\nowner_touch: none\n{_stamp_line(stamp)}")
    return {**base, "ok": True, "state": "live", "branch": _branch(root), "commit": commit,
            "ledger_change_id": row["change_id"], "reindex": reindex(root, qmd),
            "searchable": _branch(root) in LIVE_BRANCHES and not _dirty(root)}


# ------------------------------------------------------------ N4 correction loop

def _canonical_files(root: pathlib.Path) -> list[pathlib.Path]:
    out = []
    for d in EDITABLE_DIRS:
        base = root / d
        if base.is_dir():
            out += [p for p in base.rglob("*.md") if p.is_file()]
    return out


def _resolve(root: pathlib.Path, target: str) -> pathlib.Path | None:
    t = target.strip()
    p = root / t
    if p.is_file():
        return p
    for f in _canonical_files(root):
        if f.stem == t:
            return f
        try:
            if str(load_markdown_frontmatter(f)[0].get("id") or "") == t:
                return f
        except Exception:  # noqa: BLE001
            continue
    return None


def _id_of(root: pathlib.Path, p: pathlib.Path) -> str:
    try:
        return str(load_markdown_frontmatter(p)[0].get("id") or p.relative_to(root).as_posix())
    except Exception:  # noqa: BLE001
        return p.relative_to(root).as_posix()


def _freeze_words(root: pathlib.Path, words: str, touch: str, today: str) -> tuple[str, str, str]:
    data = words.encode("utf-8")
    digest = hashlib.sha256(data).hexdigest()
    orig_rel = f"{WORDS_DIR}/{digest}.txt"
    orig = root / orig_rel
    if not orig.exists():  # an existing original is never rewritten
        orig.parent.mkdir(parents=True, exist_ok=True)
        orig.write_bytes(data)
    sid = f"{_prefix(root)}-src-{digest[:12]}"
    rec_rel = f"02-sources/records/{sid}.md"
    rec = root / rec_rel
    if not rec.exists():
        rec.parent.mkdir(parents=True, exist_ok=True)
        rec.write_text(
            "---\n"
            f"id: {sid}\ntype: source-record\ntitle: \"Owner words {today}\"\nfilename: {digest}.txt\nformat: txt\n"
            f"sha256: {digest}\noriginal_path: {orig_rel}\nauthority_scope: author-confirmation\n"
            f"validation_status: author-confirmed\nstatus: registered\nholdings_tier: registered\n"
            f"owner_touch: {touch}\nowner_touch_at: {today}\nowner_touch_ref: {sid}\n"
            f"created: {today}\nupdated: {today}\n---\n\n# Owner words {today}\n\n"
            "Verbatim (also frozen byte-for-byte in the original):\n\n> " + words.replace("\n", "\n> ") + "\n",
            encoding="utf-8", newline="\n")
    return sid, orig_rel, rec_rel


def correct(root: pathlib.Path, *, words: str, stamp: dict[str, Any], target: str | None = None,
            find: str | None = None, replace: str | None = None, with_: str | None = None,
            set_values: dict[str, str] | None = None, touch: str = "corrected", qmd: bool = True, full_gate: bool = True) -> dict[str, Any]:
    root = pathlib.Path(root).resolve()
    stamp = check_stamp(stamp)
    if not words.strip():
        raise BlackBoxError("E_NO_WORDS", "his words are required verbatim")
    if touch not in OWNER_TOUCH or touch == "none":
        raise BlackBoxError("E_TOUCH", f"touch must be one of {OWNER_TOUCH[1:]}")
    if not target and not find:
        raise BlackBoxError("E_NO_TARGET", "give --target (id from the answer's trace) or --find 'text'")
    if target:
        path = _resolve(root, target)
        if path is None:
            return {"ok": False, "state": "refused", "reason": f"target {target} not found"}
    else:
        hits = [p for p in _canonical_files(root) if find in p.read_text(encoding="utf-8", errors="replace")]
        if len(hits) != 1:
            return {"ok": False, "state": "refused", "candidates": sorted(_id_of(root, p) for p in hits),
                    "reason": "no record contains that text" if not hits else "more than one record matches; pass --target"}
        path = hits[0]
    if path.relative_to(root).as_posix().startswith("_originals/"):
        raise BlackBoxError("E_ORIGINAL", "originals are never edited; correct the derived record")
    land(root, stamp, full_gate)
    today = _today()
    rid = _id_of(root, path)
    rel = path.relative_to(root).as_posix()
    sid, orig_rel, words_rec = _freeze_words(root, words, touch, today)
    cid = "cor-" + hashlib.sha256(f"{rid}|{words}|{_now()}".encode()).hexdigest()[:12]
    open_row = {"at": _now(), "kind": "owner-correction", "state": "open", "correction_id": cid, "target": rid,
                "target_path": rel, "words_source_id": sid, "words_sha256": hashlib.sha256(words.encode()).hexdigest(),
                "words": words, "touch": touch}
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    fm_lines, body = _split(text)
    if replace is not None:
        if replace not in body:
            _append_jsonl(root, CORRECTIONS_REL, {**open_row, "reason": f"text {replace!r} not found in {rid}"})
            _commit(root, f"correction {cid} open: text not found in {rid}\n\n{_stamp_line(stamp)}",
                    [CORRECTIONS_REL, orig_rel, words_rec])
            return {"ok": False, "state": "open", "correction_id": cid, "words_source_id": sid,
                    "reason": f"text {replace!r} not found in {rid}; nothing in the record changed"}
        body = body.replace(replace, with_ or "")
    note = (f"\n## Owner corrections\n\n" if "## Owner corrections" not in body else "\n")
    note += (f"- {today} · {touch} by owner · [[{sid}]] · \"{words.strip()}\""
             + (f" · superseded wording: \"{replace}\"" if replace is not None else "") + "\n")
    text = _join(fm_lines, body.rstrip("\n") + "\n" + note)
    text = set_fields(text, {"owner_touch": touch, "owner_touch_at": today, "owner_touch_ref": sid,
                             **(set_values or {})})
    text = append_list_item(text, ("supporting_sources", "sources", "source_records"), sid)
    path.write_text(text, encoding="utf-8", newline="\n")
    _append_jsonl(root, CORRECTIONS_REL, open_row)
    errs = validate(root, full_gate)
    if errs:
        subprocess.run(["git", "checkout", "--", rel], cwd=root, capture_output=True)
        _append_jsonl(root, CORRECTIONS_REL, {**open_row, "at": _now(), "reason": errs[0][:500]})
        _commit(root, f"correction {cid} open: validators red\n\n{_stamp_line(stamp)}", [CORRECTIONS_REL, orig_rel, words_rec])
        return {"ok": False, "state": "open", "correction_id": cid, "reason": errs}
    append_change(root, action="edit", targets=[rid], stamp=stamp, reason=f"owner {touch}: {words.strip()}",
                  sources=[{"path": orig_rel, "sha256": open_row["words_sha256"]}])
    commit_a = _commit(root, f"correction {cid}: {rid} {touch} by owner\n\nwords: {words.strip()}\n{_stamp_line(stamp)}")
    _append_jsonl(root, CORRECTIONS_REL, {"at": _now(), "kind": "owner-correction", "state": "fixed",
                                          "correction_id": cid, "target": rid, "commit": commit_a,
                                          "words_source_id": sid})
    commit_b = _commit(root, f"correction {cid} fixed in {commit_a[:12]}\n\n{_stamp_line(stamp)}", [CORRECTIONS_REL])
    return {"ok": True, "state": "fixed", "correction_id": cid, "target_id": rid, "target_path": rel,
            "words_source_id": sid, "words_original_path": orig_rel, "commit": commit_a, "register_commit": commit_b,
            "reindex": reindex(root, qmd)}


# ------------------------------------------------------------ validator (N2, N5)

def _records(root: pathlib.Path):
    for d in RECORD_DIRS:
        base = root / d
        if base.is_dir():
            for p in sorted(base.rglob("*.md")):
                try:
                    fm, _ = load_markdown_frontmatter(p)
                except Exception:  # noqa: BLE001
                    continue
                if fm:
                    yield p, fm


def check(root: pathlib.Path, branches: bool = True) -> list[tuple[str, str]]:
    root = pathlib.Path(root)
    out: list[tuple[str, str]] = []
    ids = {str(fm.get("id")) for _, fm in _records(root)}
    missing = 0
    for p, fm in _records(root):
        rel = p.relative_to(root).as_posix()
        if "owner_touch" not in fm:
            missing += 1
            continue
        v = str(fm.get("owner_touch"))
        if v not in OWNER_TOUCH:
            out.append(("error", f"{rel}: owner_touch {v!r} not one of {', '.join(OWNER_TOUCH)}"))
            continue
        if v != "none":
            ref = str(fm.get("owner_touch_ref") or "")
            if not fm.get("owner_touch_at") or not ref:
                out.append(("error", f"{rel}: owner_touch {v} needs owner_touch_at and owner_touch_ref"))
            elif not ref.startswith("legacy:") and ref not in ids:
                out.append(("error", f"{rel}: owner_touch_ref {ref} does not resolve to a record"))
    if missing:
        out.append(("warning", f"{missing} record(s) without owner_touch; run scripts/migrate_black_box.py --apply"))
    rows = read_corrections(root)
    fixed = {r["correction_id"] for r in rows if r.get("state") == "fixed"}
    for r in rows:
        if r.get("state") == "open" and r["correction_id"] not in fixed and r.get("kind") != "owner-correction":
            out.append(("warning", f"open {r.get('kind')} {r['correction_id']}: {str(r.get('reason'))[:160]}"))
        elif r.get("state") == "open" and r["correction_id"] not in fixed and r.get("reason"):
            out.append(("warning", f"open correction {r['correction_id']} on {r.get('target')}: {str(r.get('reason'))[:160]}"))
        if r.get("state") == "fixed":
            p = _resolve(root, str(r.get("target")))
            if p is None:
                out.append(("error", f"correction {r['correction_id']}: target {r.get('target')} missing"))
    if branches and (root / ".git").exists():
        live = _live_branch(root)
        if live:
            for b in git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads", check=False).split():
                if b != live and git(root, "rev-list", "--count", f"{live}..{b}", check=False) not in ("", "0"):
                    out.append(("warning", f"branch {b} has work not on {live}; land it (migrate_black_box.py --apply --land)"))
    return out


# ------------------------------------------------------------ migration of an instance

def migrate(root: pathlib.Path, *, apply: bool = False, land_branches: bool = False,
            stamp: dict[str, Any] | None = None, full_gate: bool = True) -> dict[str, Any]:
    root = pathlib.Path(root).resolve()
    todo, legacy, invalid = [], [], []
    for p, fm in _records(root):
        rel = p.relative_to(root).as_posix()
        if "owner_touch" not in fm:
            todo.append(p)
        elif str(fm["owner_touch"]) not in OWNER_TOUCH:
            invalid.append(rel)
        elif str(fm["owner_touch"]) != "none" and not (fm.get("owner_touch_at") and fm.get("owner_touch_ref")):
            legacy.append((p, fm))
    live = _live_branch(root) if (root / ".git").exists() else None
    unmerged = {}
    if live:
        for b in git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads", check=False).split():
            n = git(root, "rev-list", "--count", f"{live}..{b}", check=False)
            if b != live and n not in ("", "0"):
                unmerged[b] = int(n)
    proposals = sorted(p.relative_to(root).as_posix() for p in (root / "_proposals/records").glob("*")
                       if p.is_file()) if (root / "_proposals/records").is_dir() else []
    report = {"apply": apply, "backfill": len(todo), "legacy_completed": len(legacy), "invalid_owner_touch": invalid,
              "branch": _branch(root) if live else None, "dirty_paths": len(_dirty(root)) if live else None,
              "unmerged_branches": unmerged, "proposals_as_candidates": len(proposals),
              "corrections_register": (root / CORRECTIONS_REL).exists()}
    if not apply:
        return report
    stamp = check_stamp(stamp)
    if land_branches and live:
        report["landing"] = [land(root, stamp, full_gate)]
        for b in list(unmerged):
            if b == report["landing"][0].get("from"):
                continue
            cp = subprocess.run(["git", "merge", "--no-ff", "--no-commit", b], cwd=root, capture_output=True, text=True)
            errs = [] if cp.returncode == 0 else ["merge conflict"]
            errs = errs or validate(root, full_gate)
            if errs:
                subprocess.run(["git", "merge", "--abort"], cwd=root, capture_output=True)
                report["landing"].append({"from": b, "merged": False, "reason": errs[0][:300]})
            else:
                git(root, "commit", "-q", "-m", f"black-box migration: land {b}\n\n{_stamp_line(stamp)}")
                report["landing"].append({"from": b, "merged": True})
    for p in todo:
        p.write_text(set_fields(p.read_text(encoding="utf-8"), {"owner_touch": "none"}), encoding="utf-8", newline="\n")
    for p, fm in legacy:
        vals = {}
        if not fm.get("owner_touch_at"):
            vals["owner_touch_at"] = str(fm.get("updated") or fm.get("created") or _today())
        if not fm.get("owner_touch_ref"):
            vals["owner_touch_ref"] = "legacy:pre-1.6"
        p.write_text(set_fields(p.read_text(encoding="utf-8"), vals), encoding="utf-8", newline="\n")
    reg = root / CORRECTIONS_REL
    if not reg.exists():
        reg.parent.mkdir(parents=True, exist_ok=True)
        reg.write_text("", encoding="utf-8")
    cfg = root / "00-system/configuration/validators.json"
    if cfg.exists():
        doc = json.loads(cfg.read_text(encoding="utf-8"))
        if not any(v.get("check_id") == "black_box" for v in doc.get("validators", [])):
            doc.setdefault("validators", []).append(BLACK_BOX_VALIDATOR)
            cfg.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8", newline="\n")
    append_change(root, action="audit", targets=["black-box-migration"], stamp=stamp,
                  reason=f"black-box 1.6 migration: backfill {len(todo)}, legacy {len(legacy)}, "
                         f"proposals now candidate material {len(proposals)}")
    if live:
        report["commit"] = _commit(root, f"black-box 1.6 migration: owner_touch backfill, CORRECTIONS register, "
                                         f"validator\n\n{_stamp_line(stamp)}")
    return report


BLACK_BOX_VALIDATOR = {"authority": "black-box wiki gate (owner_touch, corrections register)", "autodiscovered": False,
                       "check_id": "black_box", "command": ["python", "scripts/check_black_box.py"],
                       "output_format": "text"}
