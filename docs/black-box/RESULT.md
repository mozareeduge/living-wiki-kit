# M-113 U1 — black-box wikis: result

State: **built, not checked at the owner's surface** (R2 not run; no instance migrated, by mission rule).

## Protects
- protects: N1 — `wiki_intake_live` puts a given file on `main` in the same run (side-branch checkout landed, dirty work rescue-committed), searchable; test `test_intake_is_live_on_main_with_owner_touch_none_and_traceable` (full governance gate), `test_side_branch_checkout_is_landed_not_parked`.
- protects: N2 — every new record has `owner_touch: none`; `check_black_box.py` (validator `black_box`) rejects bad or half-filled values; tests `test_validator_rejects_bad_owner_touch`, `test_migration_dry_run_writes_nothing_and_apply_backfills_none`.
- protects: N3 — hits carry `trace_ref`; `wiki_trace` returns route record → source → original with sha256 verified and a locator; e2e test above.
- protects: N4 — `wiki_correct` (CLI + MCP) keeps his words verbatim as a new original, fixes the record in place, sets `owner_touch: corrected`, `CORRECTIONS.jsonl` open → fixed with commit, next search reflects it; tests `test_correction_is_captured_verbatim_fixed_in_place_and_keeps_original`, `test_correction_that_cannot_apply_stays_open_with_reason`, `test_ambiguous_find_is_refused_with_candidates`.
- protects: N5 — `_originals` bytes hashed before/after a correction are equal; old wording kept as "superseded wording"; DESIGN §1 keeps every SYSTEM_DESIGN §2 function except the approval gate.

## Decisions / deviations from the brief
- Version **1.6.0**, branch `system/black-box-1.6` (the brief said 1.5; 1.5.0 was already released on origin/main).
- Version strings in entry pages not bumped (CHANGELOG says "1.6.0 (unreleased)") to keep the entry-page freshness gate stable; bump at release.
- Ingest status stays `pending-registration` (census wording, existing tests); "live" = committed on `main` + searchable.
- Kit-independence rule (owner 13 Oct): instance names neutralised in tracked files; the named rollout table is at `.mission-evidence/M-113.1.ROLLOUT.named.md` in the main kit checkout (untracked). Needs re-frozen with that written reason; R1 gate PASS.
- Merged into local `main` as one squash commit so earlier branch commits that named instances do not enter `main` history. Not pushed.

## Not checked
- R2 through the owner's real surface (a real chat correction on a real instance).
- QMD reindex path (tests run with `qmd=False`; only the SQLite FTS index was exercised).
- `--land` on a real instance with conflicting branches; MCP `wiki_correct` exercised only by import, not over stdio.
- Skills/LIFECYCLE/README wording beyond AGENTS.md, CLAUDE.md, SYSTEM_DESIGN §6, CONTROLLED_VOCABULARY, CHANGELOG.
