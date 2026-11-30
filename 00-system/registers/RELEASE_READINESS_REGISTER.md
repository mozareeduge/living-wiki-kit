---
id: release-readiness-register
type: register
title: Release Readiness Register
refresh_policy: per-release
updated: '2026-11-30'
---

# Release Readiness Register

Release: kit 1.6.0 (2026-11-30).

| Gate | State | Evidence |
|---|---|---|
| `validate_repo.py --full` | PASS | kit checkout, 2026-11-30 |
| `validate_content_release.py` | PASS | kit checkout, 2026-11-30 |
| Kernel gates (`wiki_validate`, `wiki_state`, `wiki_evidence`, `wiki_profiles`) | PASS | kit checkout, 2026-11-30 |
| Test suite (`tests`, `scripts/tests`, `scripts/capture/tests`) | PASS, 675 passed | kit checkout, 2026-11-30 |
| `release_smoke.py` (fresh wiki, ingest/retrieve/enrichment) | PASS | kit checkout, 2026-11-30 |
| GitHub Actions "Validate Wiki" | self-hosted runner `mozare-pc`, re-registered 2026-11-30 | runs on every push to `main` |
| QMD configured + embedded | optional, not configured | — |
| Backup ZIP | none yet | — |

Static pass ≠ local operational pass. Keep this register honest: a gate is
green only with decisive command output behind it.
