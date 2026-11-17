# Black-box wikis — design (kit 1.6.0, mission M-113 U1)

State: designed after the needs were frozen (`REALITY.json`, N1–N5). Built on
what kit 1.5.0 + OM-888 already ship (`CHANGE_LEDGER.jsonl`, `wiki_trace`,
`wiki_feedback`). Version is **1.6.0**, not 1.5: 1.5.0 is already released
(files in, exact passages out).

```mermaid
flowchart LR
  F[file / note he gives] -->|wiki_intake_live| O[_originals + source record\nowner_touch: none]
  O -->|validators green| M[(main: live, committed,\nFTS + scoped qmd)]
  M -->|search / context pack\nhits carry ids + trace_ref| A[agent answer]
  A -->|wiki_trace id| T[object -> claim -> source -> _originals\nsha256 verified + locator]
  W["'X is wrong, it is Y'\n(any chat)"] -->|wiki_correct| C[his words frozen as new original\n+ author-confirmation source]
  C --> R[record fixed in place\nowner_touch: corrected]
  R --> L[CORRECTIONS.jsonl open->fixed\n+ ledger row + commit]
  L --> M
```

## 1. What stays and what changes (SYSTEM_DESIGN §1–2, §5, line by line)

| Function (SYSTEM_DESIGN) | 1.6.0 | How |
|---|---|---|
| §1 numbered layers, templates | kept | templates gain `owner_touch` fields |
| §1 deterministic validators + CI gate | kept, extended | new `check_black_box.py` registered in `validators.json` |
| §1 agent rules + skills | kept, rewritten | intake/write skills point at the live path; no "wait for review" |
| §1 capture core (noncanonical captures) | kept | captures stay noncanonical; his *correction words* become author-confirmation sources (below) |
| §1 interchange/public export | kept | untouched |
| §1 MCP read/search/propose | kept, extended | hits carry `trace_ref`; new write tool `wiki_correct` (capture profile) |
| §1 controlled vocabulary | kept, extended | `owner_touch` values added |
| §2.1 preservation: `_originals/` immutable, SHA-256, corrections enter as new artifacts | kept, **strengthened** | `wiki_correct` stores his words as a *new* original (`_originals/owner-words/<sha>.txt`), never edits an existing one; tests compare every original's sha256 before/after |
| §2.2 authority hierarchy (8 levels) | kept as **labels** | model output still labelled level 7 / agent-made; his words are level 3 (author confirmation); a label says how strong a piece is, it no longer decides whether it may enter |
| §2.2 "only recorded evidence or a stamped adjudication upgrades" | kept | his correction *is* recorded evidence (a source record); fluency still upgrades nothing |
| §2.3 record grammar, relation before type, object before kind, claim permissions, residue | kept | untouched |
| §2.4 search is a route, never evidence | kept, strengthened | every hit names its id and the trace call; the trace ends at bytes + sha256, not at a score |
| §2.5 convergence of write paths: branch → validator green → **reviewable diff → merge** | **changed (the one removal)** | the *human approval gate* is removed: agent writes land on `main` in the same run once validators pass; the diff stays in git history (still reviewable, never awaited). "Conversational edits never modify the wiki" becomes: his conversational *corrections* modify the wiki **through** `wiki_correct` (verbatim capture + stamped commit), never by free editing |
| §5 `_originals/` immutable | kept | |
| §5 "model output candidate-tier; proposals inert until a human moves them" | **changed** | model output stays *labelled* candidate/agent-made but is live and usable; `_proposals/` stays for optional structured suggestions, it is not a queue anyone must clear; ordinary intake never uses it |
| §5 search ≠ evidence | kept | |
| §5 branches, no force-push, no `--no-verify`, no credentials | kept, narrowed | short-lived branches allowed for a run, but a run **ends merged on main**; a run that cannot pass validators leaves an `open` row in CORRECTIONS/ledger with the reason, not a parked branch |
| §5 governance gates before success | kept | `wiki_validate.py` + `wiki_state.py check` run inside intake/correct before commit |
| §5 handoff after consequential work | kept | |
| §5 "`main` is the last accepted state" | changed wording | `main` is the **live** state; acceptance by him is metadata (`owner_touch: accepted`) |
| Contradictions and residue kept | kept | a correction that contradicts an original never removes the original; both stay in the trace (§4 boundary) |

Only the human-approval gate is removed. Nothing else in §2 is dropped.

## 2. `owner_touch` metadata (N2)

Flat frontmatter on source, object and claim records (flat so Obsidian
Bases, grep and QMD can filter without nested YAML):

```yaml
owner_touch: none | commented | corrected | modified | accepted
owner_touch_at: 2026-11-18          # required when not none
owner_touch_ref: pfx-src-1a2b3c4d5e6f  # source record holding his words; required when not none
```

- Intake writes `none`. `wiki_correct` writes `corrected`; `--touch commented|modified|accepted`
  records his comment / own edit / approval as *added* evidence with the same capture path.
- Schemas (`source-record`, `object-record`, `claim-object`) gain the enum.
- Validator `check_black_box.py`: invalid value = **error**; non-`none` without `_at`/`_ref`
  = **error**; `_ref` that does not resolve = **error**; missing field = **warning** (old
  records) until `migrate_black_box.py --apply` backfills.

## 3. Trace on every answer (N3)

- `wiki_search` / `annotate_hits`: every hit gets `trace_ref` (the id to pass to `wiki_trace`)
  and its correction state; hits always carry `record_id` or `path`.
- `context_pack` records already carry ids; the pack gains `trace_hint` naming `wiki_trace`.
- `wiki_trace` (OM-888) output gains `owner_touch` on the record and every source, a
  `route` list (`object/claim id -> source id -> _originals path`) and a `locator`
  (extracted-text path + first matching line when a quote is given).
- Good anchor: `claim pfx-clm-0042 · owner_touch: corrected 2026-11-18 (pfx-src-…) · rests on pfx-src-75fc… 'quote'`.

## 4. Correction loop (N4) — `scripts/wiki_correct.py` + MCP `wiki_correct`

Input: `--words` (his sentence, verbatim), `--target` id/path (from the answer's ids) or
`--find "wrong text"` (search canonical layers), fix as `--replace OLD --with NEW` and/or
`--set field=value`, `--touch` (default `corrected`), stamp flags (OM-888).

1. Freeze his words: bytes → `_originals/owner-words/<sha256>.txt` (new file; existing never
   rewritten) + source record `<pfx>-src-<sha12>` (`authority_scope: author-confirmation`,
   `owner_touch: <touch>`, ref = itself).
2. Append `CORRECTIONS.jsonl` row `state: open` (correction_id, target, words sha256, source id).
3. Fix in place on the derived record (never `_originals/`, never another author's original):
   replace text / set field; append a `## Owner corrections` line with date, source id, his
   quote and the previous text (so the old reading stays visible); add the source id to the
   record's `sources` list; set `owner_touch`.
4. Run validators; commit on the current branch (main in a live wiki); append ledger row
   (`action: edit`, reason = his words) and `CORRECTIONS.jsonl` row `state: fixed` + commit.
5. Reindex: portable FTS is rebuilt on next search; scoped `qmd update` best-effort and
   reported (`reindex: done|skipped(no qmd)`).
6. If OLD text is not found or validators fail: nothing in the record changes, the row stays
   `open` with the reason, exit 2 — the agent re-targets, nothing waits on him.

Boundary: his correction contradicts an original → original untouched; the derived record
follows his words; the trace shows the original source **and** his correction source.

## 5. Live intake (N1) — `scripts/wiki_intake_live.py`

One command: ingest (1.5.0 core: convert → original → source record → extracted text →
chunks) → status `registered`, `owner_touch: none` → structure hook → validators → one
commit on main holding original + record + text + ledger `intake` row → scoped qmd update.
If the checkout is not `main`/`master` it **refuses** (`E_NOT_LIVE`, exit 2, nothing
written) and names `migrate_black_box.py --apply` as the way to land that branch; it never
commits to a side branch. `--inbox` takes every file in `01-inbox/drop/` in one run.
The 1.5.0 core itself (also used by MCP `wiki_ingest_file`) now writes `owner_touch: none`;
its `pending-registration` wording no longer means "wait for review".

## 6. Migration of an instance — `scripts/migrate_black_box.py` (dry-run default, `--apply`)

Reports and (with `--apply`): backfill `owner_touch: none` where missing (or `accepted` when the
record already says `validation_status: author-confirmed`); create empty `CORRECTIONS.jsonl`;
register `check_black_box.py` in `validators.json`; list parked `intake/*` and other unmerged
branches with ahead counts and whether they merge cleanly (`--merge-branches` merges those that
merge cleanly and pass validators; others are listed with the reason); list open proposals and
record them in the migration report as candidate material (no longer a queue). Every apply
appends one ledger `audit` row.

## 7. Risks → tests

| Risk | Test |
|---|---|
| a tool edits `_originals/` | e2e: sha256 of every original before == after |
| correction lost / not effective | e2e: record text changed, CORRECTIONS open→fixed, search finds new text |
| invalid `owner_touch` reaches main | validator test: bad value → error |
| answer without ids | e2e: search hit has `trace_ref` resolving to original + sha256 |
| migration silently changes content | migrate test: dry-run writes nothing; apply only adds fields |

## 7b. R1 round-1 fixes (binding; override §2–§6 where they differ)

1. **Never parks, never refuses (N1, N4) — round 2.** `wiki_intake_live` and `wiki_correct`
   always write to `main`/`master`. If the instance checkout is on another branch (my-wiki,
   anja, intermedia today), the tool opens a temporary `git worktree` of main, does the whole
   run there, commits, and removes the worktree; the person's checkout and its dirty files are
   not touched. So material given mid-chat lands on main even before the migration runs.
   (`E_NOT_LIVE` remains only for a repo with no main/master branch at all.)
   **Round 3:** in that same run, the tool then lands the checkout itself (the `--land` step of
   §7b.2, called in-process, not left to a later agent): rescue-commit the dirty paths on the
   side branch, switch the checkout to main, merge the side branch when it merges cleanly and
   validators pass. After that the folder on disk = main, so FTS, MCP and the scoped
   `qmd update` (always run against the instance folder) see the new record. Only if the side
   branch conflicts does the checkout move to main *without* that branch (its commits stay on
   the branch, listed as an open row) — the new material is still on disk and searchable;
   the receipt says `searchable: true|false` with the reason, never silently.
10. **Failure path and who resumes (N1).** If validators fail on the new intake, the commit is
   not made; the original bytes are kept (copied to `01-inbox/drop/` — never lost) and an
   `open` row with the validator message is appended to `00-system/registers/CORRECTIONS.jsonl`
   (`kind: intake-failure`). `check_black_box.py` reports every `open` row and every branch not
   merged into main as a **warning** in `wiki_validate`, which every agent must run before
   claiming success (CLAUDE.md rule 10); the agent rule in AGENTS.md is "clear open rows and
   unmerged branches (via `migrate_black_box.py --apply --land`) before new work". So the next
   agent run in that wiki resumes it, without him.
2. **Uncommitted paths (N1).** `migrate_black_box.py` reports dirty paths per instance;
   `--apply --land` commits them (stamped "rescue" commit, nothing discarded) on the current
   branch, then switches to main and merges every branch that merges cleanly and passes
   validators; conflicts/red validators stay listed with the reason in the migration report
   and ledger (`audit` row) — the next agent run resolves them, not him.
3. **Clean tree (N1, N4).** Intake: one commit holds everything incl. the ledger row (the row
   cites sources, not its own commit). Correction: commit A = his-words original + source +
   record fix + `open` row + ledger row; commit B = `fixed` row naming commit A. Tree clean after.
4. **Trigger (N1, N4).** AGENTS.md / CLAUDE.md / wiki-intake + wiki-write skills: any agent
   given material for a wiki runs `wiki_intake_live` in the same turn; any "this is wrong /
   change it" from him runs `wiki_correct` in the same turn. No ticket, no question back.
   `--inbox` drains `01-inbox/drop/`.
5. **Backfill (N2).** Migration backfills only `owner_touch: none`; it never infers
   `accepted`. Legacy values already present (e.g. Softfin's improvised field): kept if in the
   enum, with `owner_touch_at` = record `updated` and `owner_touch_ref: legacy:pre-1.6` when
   missing (the validator accepts `legacy:` refs); values outside the enum are listed as
   findings, not rewritten.
6. **Locator always (N3).** Every trace source has `locator: {extracted_text, lines}`; with a
   quote, the matching line number. Path-only hits are resolved to their frontmatter id before
   `trace_ref` is set; 1.5.0 chunk hits already carry `source_ref` = source record id, which is
   their `trace_ref`.
7. **Ambiguous `--find` (N4).** More than one match → refuse, list the ids, exit 2.
8. **Old wording (N4).** The `## Owner corrections` section labels the previous text
   "superseded wording"; the body holds the corrected text, so answers read the new text first.
9. **Bypass (N5).** Direct edits that skip the tools are still caught: `check_black_box.py`
   runs in `wiki_validate` (pre-commit + CI), so an invalid `owner_touch` or a CORRECTIONS row
   without its record change fails the gate.

## 8. OSS survey (build principle)

Surveyed: git itself (history + blame = reversible audit), W3C PROV-O (already exported by
the kit), Obsidian Bases (reads flat frontmatter), QMD (already the search). Picked all four
as-is. Custom code only for the glue no piece covers: the owner-touch field + validator, the
correction command that ties verbatim words → record fix → register, and the migration.
