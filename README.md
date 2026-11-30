# Living Wiki Kit

A starter package for building **living genetic archives** — private,
Git-versioned, Obsidian-readable wikis that preserve sources immutably and
record how works, concepts, claims, and relations change over time, under a
strict evidence-authority governance model.

An independent project: the kit is developed and released on its own, and
every wiki made from it is a separate repository that the kit never reaches
into. New wikis can be instantiated in minutes with the same guarantees.

## Start here

1. `SYSTEM_DESIGN.md` — what the system is and why (read first)
2. `INSTANTIATE.md` — create a new wiki from this kit
3. `HOME.md` — the instance entry page (edit per instance)
4. `SETUP_GUIDE_WINDOWS.md` — Windows install: Git, Obsidian, Python, QMD
5. `SEARCH_GUIDE.md` — authority-aware retrieval
6. `GPT_WORKFLOW.md` — using a cloud LLM as content author, safely
7. `CLAUDE.md` / `AGENTS.md` — rules any AI harness inherits

## The one non-negotiable rule

Files under `_originals/` are never edited, renamed, moved, or replaced.
A correction enters as a new artifact. Every artifact is checksummed; the
checksum detects alteration, never truth.

Current corpus snapshot: `wiki-corpus-empty`
Registered source artifacts: 0
Artifacts held: 0

Live truth: `00-system/registers/CORPUS_STATE.json` and
`MATERIALS_INDEX.jsonl` — this page restates register values only as
verified-at-instantiation anchors, refreshed in the same change as the
registers.

## Kit version

`1.6.0` — black-box wikis. Material goes live in the same run
(`wiki_intake_live`), every record says whether the owner touched it
(`owner_touch`), every answer walks back to the bytes (`trace_ref` and
`wiki_trace` with route and locator), and "this is wrong, it is Y" fixes the
record in place (`wiki_correct`) while keeping his words and the original
bytes. Existing wikis move with `migrate_black_box.py` (dry run by default).
See `docs/black-box/DESIGN.md`.

Before that, `1.5.0` — files in, exact passages out. Add a PDF, Word, EPUB or
other file and the original is kept exact; ask a question and get the exact
passages, each with its source, position and authority; model notes help
search but are always marked non-evidence; retries never write twice; the
server also runs over HTTP (read-only remotely until sign-in ships). See
`QUICKSTART.md` §5–6.

Before that, `1.4.0` — perspectives complete, an independent kit. Lenses highlight
relationships (optional `relation_type`) and set section order; active
profiles explain why records surface and offer their lenses; six practices
(one in Persian) run on the unchanged kernel; profiles can make rules
stricter from a closed set; label aliases help search meet your vocabulary;
`instantiate.py --profile` chooses profiles at setup; every change is
checked by creating a fresh wiki in CI. Built on `1.3.0` (governance kernel
+ adaptive semantics). See `CHANGELOG.md` for the full release history.

## The authority rule

Everything an AI produces is candidate material. Fluency never upgrades it.
Retrieval scores organize attention; they are never evidence. Content changes
reach the wiki only through a validated path that names who made them (model,
provider, effort, host, harness). No human approval wait: the owner corrects
after the fact, and a correction is appended, never a deletion (OM-888).

## Validate

```bash
python scripts/validate_repo.py --full
python scripts/validate_content_release.py   # once the wiki layer is populated
```

## License / reuse

A reusable research instrument. If you
instantiate a wiki from this kit, keep the governance invariants
(`SYSTEM_DESIGN.md` §5) intact — they are the system.
