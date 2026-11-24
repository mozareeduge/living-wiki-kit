"""Images are held byte-for-byte at intake; no text is guessed from them."""
from __future__ import annotations

import hashlib
import json
import pathlib
import shutil
import struct
import subprocess
import sys
import zlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

SKIP = shutil.ignore_patterns(".git", "_search", "__pycache__", ".pytest_cache", "node_modules",
                              ".maws", ".mission-evidence", "_exports", "_audits")


def _git(root: pathlib.Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout.strip()


def _png_bytes() -> bytes:
    def chunk(tag: bytes, data: bytes) -> bytes:
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\x00\xff\x00\x00"))
            + chunk(b"IEND", b""))


@pytest.fixture()
def clean_wiki(tmp_path: pathlib.Path) -> pathlib.Path:
    """Fresh instantiated kit from tracked files (pattern from test_i1_ingest.py)."""
    listed = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True,
                            check=True).stdout.decode("utf-8").split("\0")
    wiki = tmp_path / "wiki"
    for rel in filter(None, listed):
        src = ROOT / rel
        if src.is_file():
            (wiki / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, wiki / rel)
    res = subprocess.run(
        [sys.executable, "scripts/instantiate.py", "--name", "Test Wiki", "--prefix", "tst"],
        cwd=wiki, capture_output=True, text=True,
    )
    assert res.returncode == 0, res.stdout + res.stderr
    return wiki


@pytest.fixture(scope="module")
def template(tmp_path_factory: pytest.TempPathFactory) -> pathlib.Path:
    """Black-box instance template with a live main branch (pattern from test_black_box.py)."""
    t = tmp_path_factory.mktemp("bbtemplate") / "wiki"
    shutil.copytree(ROOT, t, ignore=SKIP)
    (t / "00-system/registers/INSTANCE.json").write_text(
        json.dumps({"record_prefix": "tw"}), encoding="utf-8")
    _git(t, "init", "-q", "-b", "main")
    _git(t, "config", "user.email", "t@example.invalid")
    _git(t, "config", "user.name", "test")
    _git(t, "config", "core.autocrlf", "false")
    _git(t, "add", "-A")
    _git(t, "commit", "-qm", "fresh instance")
    return t


@pytest.fixture()
def wiki(template: pathlib.Path, tmp_path: pathlib.Path) -> pathlib.Path:
    w = tmp_path / "wiki"
    shutil.copytree(template, w)
    return w


def test_image_handler_and_mime_table() -> None:
    from gov_kernel import ingest

    assert ingest.MIME_TABLE[".png"] == "image/png"
    assert ingest.MIME_TABLE[".jpg"] == "image/jpeg"
    assert ingest.MIME_TABLE[".jpeg"] == "image/jpeg"
    assert ingest.MIME_TABLE[".webp"] == "image/webp"
    assert ingest.MIME_TABLE[".gif"] == "image/gif"
    for ext in (".png", ".jpg", ".jpeg", ".webp", ".gif"):
        assert ext in ingest.SUPPORTED_EXTENSIONS
    assert ingest._to_md.from_image(pathlib.Path("shot.png")) == ("", "image-held", "", True)


def test_png_ingest_freezes_original_marks_needs_ocr_and_dedupes(clean_wiki: pathlib.Path,
                                                                  tmp_path: pathlib.Path) -> None:
    from gov_kernel import ingest

    png = tmp_path / "shot.png"
    png.write_bytes(_png_bytes())
    receipt = ingest.ingest_file(png, root=clean_wiki)

    assert receipt["ok"] is True
    assert receipt["mime"] == "image/png"
    assert receipt["extraction"]["method"] == "image-held"
    assert receipt["extraction"]["status"] == "partial"
    assert receipt["extraction"]["ok"] is False
    assert "needs-ocr" in receipt["extraction"]["flags"]
    assert "NEEDS-OCR" in receipt["extraction"]["quality_note"]
    assert "do not quote" in receipt["extraction"]["quality_note"]

    sha = hashlib.sha256(_png_bytes()).hexdigest()
    assert receipt["sha256"] == sha
    assert receipt["bytes"] == len(_png_bytes())
    originals = list((clean_wiki / "_originals").rglob(f"{sha}.png"))
    assert len(originals) == 1
    assert originals[0].read_bytes() == _png_bytes()

    rec_path = clean_wiki / "02-sources" / "records" / f"{receipt['record_id']}.md"
    assert rec_path.is_file()
    rec_text = rec_path.read_text(encoding="utf-8")
    assert "sha256: " + sha in rec_text
    assert "status: pending-registration" in rec_text
    deriv = clean_wiki / "02-sources" / "text" / f"{receipt['record_id']}.extracted.md"
    assert "NEEDS-OCR" in deriv.read_text(encoding="utf-8")

    again = ingest.ingest_file(png, root=clean_wiki)
    assert again["ok"] is True
    assert again["duplicate_of"] == receipt["source_ref"]
    assert again["source_ref"] == receipt["source_ref"]
    assert again["sha256"] == sha


def test_live_cli_reports_unsupported_and_continues(wiki: pathlib.Path, tmp_path: pathlib.Path,
                                                     capsys: pytest.CaptureFixture[str]) -> None:
    import wiki_intake_live

    bad = tmp_path / "archive.zip"
    bad.write_bytes(b"PK\x03\x04 not a real archive")
    good = tmp_path / "note.txt"
    good.write_text("A held note.\n", encoding="utf-8")
    rc = wiki_intake_live.main([
        str(bad), str(good), "--repo", str(wiki),
        "--model", "test", "--provider", "test", "--effort", "medium",
        "--host", "test", "--harness", "pytest", "--no-qmd",
    ])
    lines = [json.loads(x) for x in capsys.readouterr().out.splitlines() if x.strip()]
    assert rc == 2
    assert len(lines) == 2
    assert lines[0]["ok"] is False
    assert lines[0]["file"] == str(bad)
    assert "archive" in lines[0]["error"].lower()
    assert lines[1]["ok"] is True
