# ADR 0001 — Black-box wikis: live intake, owner_touch, correction loop

- Status: accepted (owner OM-938 / OM-939, 17 Nov 2026)
- Date: 2026-11-17
- Mission: M-113 U1 · needs `docs/black-box/REALITY.json` N1–N5 · design `docs/black-box/DESIGN.md`

## Context
The kit routed every content change through a human-approved path (SYSTEM_DESIGN §2.5, §5).
In use, the owner never adjudicates: intake sat on parked `intake/*` branches or thousands of
uncommitted paths (measured 17 Nov: my-wiki 2025, intermedia 267, anja 34; primary-wiki 6 unmerged
branches). OM-888 (1.5.x) removed the gate in wording and added a stamped ledger + trace, but his
corrections were not kept verbatim, did not change the record, and no record said whether he had
touched it.

## Decision
1. Agent writes land on `main` once validators pass; his approval is never a precondition.
2. `owner_touch` (`none|commented|corrected|modified|accepted` + `_at` + `_ref`) on source,
   object and claim records; validated.
3. His words are frozen as a new original + author-confirmation source; `wiki_correct` fixes the
   derived record in place and logs `CORRECTIONS.jsonl` (open → fixed with commit).
4. Every answer path names ids and a `trace_ref`; `wiki_trace` ends at sha256-verified bytes.
5. Kept: immutable originals, authority tiers (as labels), contradictions kept, search ≠ evidence,
   validators, stamped history.

## Consequences
- Good: material is usable the same day; errors are found by trace and fixed by his word.
- Bad: unreviewed agent synthesis is live; mitigated by labels (agent-made, level 7), the
  `owner_touch: none` marker, validators and one-command correction.
- Instances must run `migrate_black_box.py` (see `docs/black-box/ROLLOUT.md`).

## Tests
`tests/test_black_box.py` (end-to-end intake → trace → correct, originals unchanged; validator;
migration dry-run/apply).
