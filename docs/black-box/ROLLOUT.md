# Black-box 1.6.0 — rollout per instance

Instance names are kept outside the public kit (kit-independence rule, 13 Oct 2026); the operator's name map sits with the mission evidence. Counts measured read-only on **17 Nov 2026** (git status, file counts under `_originals/`,
`02-sources/records`, `03-objects`). The migration was **not run** on any instance (mission rule).
Each instance first syncs kit 1.6.0 scripts (its usual kit-sync path), then runs the commands below.

Stamp used in every command: `--model <m> --provider <p> --effort <e> --host <h> --harness <x>`.

| # | instance | branch / dirty today | originals / records / objects | not on main | owner_touch today | proposals | run |
|---|---|---|---|---|---|---|---|
| 1 | primary-wiki | main, clean | 746 / 762 / 251 | 6 branches (audit/…mw-read-0008-full +1, intake/2026-11-11--beat-decay-poetics +2, ref/old-stash-2026-09-held-items +2, rescue/2026-11-15--oct-uncommitted-work +3, system/2026-10-02--f9-s3b-kit-sync +1, wiki/blood-jetting-second-witness +2) | 0 | 3 | dry run → `--apply --land` |
| 2 | casebook-wiki | main, clean | 94 / 94 / 143 | 0 | 0 | 1 | dry run → `--apply` |
| 3 | my-wiki | intake/2026-11-03--drive-takeout-reconciliation, **2025 dirty paths** | 805 / 805 / 22 | that branch | 0 | 6 | dry run → `--apply --land` (rescue-commits the 2025 paths first; nothing discarded) |
| 4 | softfin-product-wiki (private, Softfin only) | main, clean | 19 / 19 / 16 | 0 | **already in 33 files**; 1 CORRECTIONS file | 1 | dry run → `--apply` (legacy touches get `_ref: legacy:pre-1.6`; existing values kept) |
| 5 | anja-wiki | intake/2026-10-31--om591-rehearsal-online-simulation (+1), 34 dirty | 442 / 442 / 10 | that branch | 0 | 2 | read ANJA `AGENT-RULES.md` first; dry run → `--apply --land` |
| 6 | intermedia (mozare-intermedia-studio/wiki) | intake/2026-11-06--visible-compositing (+2), 267 dirty | 76 / 76 / 7 | that branch | 0 | 4 | read Studio `AGENT-RULES.md` + `HANDOFF.md`; keep Studio `AGENTS.md` in sync; dry run → `--apply --land` |
| — | archived-product-wiki | historical archive, **not migrated** (owner order) | — | — | — | — | none. Baseline: 23 status lines, last commit 000125e 2026-10-07; must stay so |

## Commands (per instance folder)

```
python scripts/migrate_black_box.py --repo .                       # 1. report only, writes nothing
python scripts/migrate_black_box.py --repo . --apply --land <stamp> # 2. backfill none, land branches, register validator, commit
python scripts/check_black_box.py --repo .                          # 3. 0 errors expected
python scripts/wiki_validate.py --format json                       # 4. governance gate
python scripts/wiki_state.py --repo . check
```

After that, intake is `wiki_intake_live.py FILE` and corrections are `wiki_correct.py` / MCP `wiki_correct`.

## Risks and what handles them
- **A branch does not merge cleanly or fails validators** → `--land` leaves it, lists it with the reason; the next agent resolves it (nothing deleted).
- **Huge dirty trees (my-wiki 2025, intermedia 267)** → rescue commit on the current branch before switching; review afterwards is optional, correction is by `wiki_correct`.
- **Softfin legacy owner_touch** → kept as-is, only `_at`/`_ref` completed; never re-inferred.
- **Proposals queues** → become candidate material; they no longer block anything.
- **archived-product-wiki** → excluded; re-check its status line count stays 23.
