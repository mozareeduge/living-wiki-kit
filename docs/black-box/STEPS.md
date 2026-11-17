# M-113 U1 steps

- [x] needs N1–N5 written, needs gate PASS, frozen (re-frozen once, reason recorded)
- [x] DESIGN.md + ADR 0001
- [x] R1 independent reader, 4 rounds → all-yes; R1 gate PASS
- [x] tests first (`tests/test_black_box.py`, 7 tests)
- [x] build: blackbox kernel, trace route/locator, owner_touch on ingest, 4 commands, MCP `wiki_correct`, validator registered
- [x] docs: AGENTS, CLAUDE, SYSTEM_DESIGN §6, CONTROLLED_VOCABULARY, CHANGELOG 1.6.0
- [x] full tests + wiki_validate + wiki_state + check_black_box (raw output in mission evidence)
- [x] squash-merge into local main (no push)
- [x] ROLLOUT.md (6 instances, counts of 17 Nov), RESULT.md
- [ ] migrate each instance (ROLLOUT order) — not in this mission
- [ ] R2 at the owner's surface after migration
- [ ] skills / LIFECYCLE / README wording; QMD reindex path test
