---
id: kit-system-design
type: system-document
title: "Living Wiki Kit — Operational System Design"
system_version: "1.5.0"
schema_version: "1.0.0"
status: operational-release
created: 2026-09-10
updated: 2026-09-10
source_of_truth: true
---

# Living Wiki Kit — A Starter System for Living Genetic Archives

## 1. What this kit is

This repository is an **independent, reusable system** (it began as the
generalization of one operational archive and is now developed on its own):
a private, Git-versioned, Obsidian-readable archive pattern that
preserves not only current statements but *how works, concepts, claims, and
directions changed* — a "living genetic archive."

It ships everything needed to start a **new wiki instance** for any subject:

- the numbered record-layer layout (`00-system` … `09-indexes`, `_originals`);
- record templates (source-record, object, relation-object, claim-object,
  succession-record, handoff);
- deterministic validators (structure, checksums, manifest, links, content
  release) plus a cross-tool pre-commit/CI gate;
- agent operating rules and manual-invocation skills (search, intake,
  reconcile, write, validate, handoff, voice capture);
- a governed multimodal capture core (text/audio/image → checksummed,
  deduplicated, noncanonical capture records);
- interchange export scripts (PROV-O JSON-LD, SKOS, TEI skeleton) and a
  public export tool that never writes inside the repo — shipped and
  available, not yet exercised against a populated instance (see §6 for
  the per-script status);
- an MCP server exposing read / search / propose to any AI harness;
- a controlled vocabulary so status words mean the same thing everywhere.

**This repo is not itself a populated wiki.** It is the empty, validated
instrument. Instances made from it hold the content.

Current corpus snapshot: `wiki-corpus-empty`
Registered source artifacts: 0
Artifacts held: 0

Live truth: `00-system/registers/CORPUS_STATE.json` and
`MATERIALS_INDEX.jsonl`; entry-level summaries (README/HOME/CLAUDE) are
pointer-true restatements refreshed in the same change as the registers.

## 2. The core idea (carry this, not the tooling)

1. **Preservation contract.** What arrives is frozen. `_originals/` is
   immutable; every artifact is identified by SHA-256; corrections enter as
   new artifacts, never edits.
2. **Authority hierarchy (8 levels).** Immutable original → verified external
   primary → author confirmation → accepted canonical record → derived
   witness → interpretive synthesis → candidate/AI material → generated view.
   Everything a model produces is level 7. Fluency never upgrades evidence;
   only recorded evidence or a stamped adjudication does (OM-888: agents
   adjudicate and merge on green gates; every change is stamped in
   `CHANGE_LEDGER.jsonl` and the owner corrects by retract/supersede).
3. **Record grammar.** Markdown + YAML frontmatter. Source records prove
   provenance; objects persist across profiles. Relations are recorded
   *before* they are classified ("relation before type"); objects may be
   recorded before any semantic classification is known ("object before
   kind" — see `00-system/policies/SEMANTIC_MODEL.md`). Objects carry open
   `labels` for discovery, never as evidence; consequential classifications
   belong in evidence-bearing relations or claims. Claims carry explicit
   permission (`may-note` … `blocked`); residue records why a route
   stopped.
4. **Search is a route, never evidence.** Canonical page → claim/relation →
   source record → derivative → original. A retrieval score organizes
   attention; it proves nothing. See `00-system/policies/RETRIEVAL_MODEL.md`.
5. **Convergence of write paths.** All changes travel: branch → bounded
   change or patch manifest → validator green → reviewable diff → merge → CI
   green. Conversational edits never modify the wiki.

`source_material_count` (rows registered in `MATERIALS_INDEX.jsonl`) and
`held_artifact_count` (files present under `_originals/`) are two different
counts and are not interchangeable — a held artifact need not yet be
registered.

## 3. Repository layout

```text
/
├── README.md  HOME.md  SYSTEM_DESIGN.md  SETUP_GUIDE_WINDOWS.md
├── SEARCH_GUIDE.md  GPT_WORKFLOW.md  CLAUDE.md  AGENTS.md
├── RUNBOOK_WEB_CAPTURE.md
├── .mcp.json  .claude/  .githooks/  .github/workflows/
├── 00-system/          governance: policies, schemas, templates, registers
├── 01-inbox/           raw arrivals (incl. governed captures/)
├── 02-sources/         records/ (provenance) + text/ (derivatives)
├── 03-objects/         open semantic objects (identity first, labels for
│                       discovery, relations/claims for consequential
│                       classification — never a closed kind list)
├── 04-notes/           research notes
├── 05-claims/          claim-objects with permission levels
├── 06-relations/       relation-objects (before classification)
├── 07-genesis/         lineages, events, handoffs
├── 08-outputs/         public-facing exports (review-gated)
├── 09-indexes/         navigation, Bases, dashboards
├── _originals/         immutable originals (committed)
├── _proposals/         AI proposal queue — inert until human moves it
├── _audits/ _exports/  audit reports; interchange output (git-ignored)
├── _search/            rebuildable local index (git-ignored)
└── scripts/            validators, capture core, MCP, exports, benchmarks
```

## 4. Instantiating a new wiki

See `INSTANTIATE.md` for the full checklist. Summary:

1. Clone this kit, rename the folder, `git init` (or use the template repo).
2. Run `python scripts/instantiate.py --name <wiki-name> --prefix <pfx>`.
   This rewrites the record-ID prefix (`mw-` → your prefix), renames the
   corpus state id pattern, and stamps instance metadata.
3. Register the three immutable decisions: prefix, corpus-state id, and the
   authority hierarchy wording (you may tighten it, never loosen it).
4. Validate, commit, push to a **private** remote.

## 5. Governance invariants (unchanged from the source system)

- `_originals/` is immutable. No exception, no tool privilege.
- Model output is always candidate-tier. Proposals land as durable records in
  `_proposals/records/` (adjudications in `_proposals/adjudications/`) and
  stay inert until a human moves them.
- Search scores organize attention; they are never evidence.
- Work on branches (`intake/`, `wiki/`, `system/`, `audit/`, `output/`,
  `migration/`); no force-push; no `--no-verify`; no credentials.
- Before claiming success: `python scripts/wiki_validate.py --format json` +
  `python scripts/wiki_state.py --repo . check` (the governance gates) and
  show the decisive output.
- End consequential work with a handoff in `07-genesis/handoffs/`.
- `main` is the last accepted state. Static pass ≠ local operational pass.

## 6. What each script does

| Script | Role | Status |
|---|---|---|
| `install_obsidian_field.py` | installs the local read-only Field/Reader/Route/View/Review/Health plugin into an existing vault without changing archive records or other plugins | operational |
| `create_field_demo.py` | creates an isolated fictional walkthrough vault, retains kit history, initializes governed fixture records, installs Field and requires all four governance checks to pass; refuses existing destinations | operational |
| `validate_repo.py` | structure, frontmatter identity, dup IDs, manifest/state, SHA-256 of originals, wikilinks, entry-page freshness gate (labelled snapshot/count markers + layer-count agreement on HOME/README/SYSTEM_DESIGN/CLAUDE vs the registers and record directories), holdings census helper (`held_artifact_count` / `holdings_by_tier` in `CORPUS_STATE.json` against `_originals/` and `HOLDINGS_POLICY.json`, enforced in `validate()`), mojibake guard on every source record, register refresh-policy gate | operational |
| `validate_content_release.py` | populated-layer gate: minimum counts, claim fields, orphan records, Base YAML, benchmark | operational |
| `check_against_baseline.py` | shared local-hook/CI gate: fail only on NEW errors vs `.githooks/known-baseline-errors.txt`; fails closed on validator timeout, launch failure or unparseable output | operational |
| `wiki_validate.py` | authoritative governance gate (kernel): runs the validators in `00-system/configuration/validators.json` with structured findings; fails closed | operational |
| `wiki_state.py` | kernel state: `rebuild` regenerates `SYSTEM_STATE.json`, the manifest and the accepted-evidence index from source records; `check` fails on drift; `set-axis` changes an authored axis only through `state-transitions.json` | operational |
| `wiki_evidence.py` | accepted-evidence universe (`ACCEPTED_EVIDENCE_INDEX.jsonl`): registered sources plus durably promoted captures; `check` fails on drift | operational |
| `wiki_changes.py` | OM-888 change ledger (`00-system/registers/CHANGE_LEDGER.jsonl`): `record` a stamped change (model, provider, effort, host, harness/skill), `feedback` wrong/outdated/not-needed → retract/supersede, `restore`, `trace` a page to its verbatim originals (sha256 checked), `check` the ledger | operational |
| `wiki_intake_live.py` | Black-box 1.6.0 intake: file(s) or `--inbox` → original frozen + sha256, source record `owner_touch: none`, validators, commit on `main` (lands a side-branch checkout first), ledger row, reindex; one JSON receipt per file | operational |
| `wiki_correct.py` | Black-box 1.6.0 correction: the owner's words verbatim → new original + author-confirmation source; record fixed in place (`--target`/`--find`, `--replace --with`, `--set`), `owner_touch` set, `CORRECTIONS.jsonl` open → fixed; also MCP `wiki_correct` | operational |
| `check_black_box.py` | Validator `black_box`: `owner_touch` values, `_at`/`_ref` present and resolving, fixed corrections still resolve; warns on open corrections and branches not on `main` | operational |
| `migrate_black_box.py` | Moves an instance to 1.6.0: dry-run report by default; `--apply` backfills `owner_touch: none`, completes legacy touches, registers the validator; `--land` merges side branches | operational |
| `_bb_cli.py` | Shared stamp flags (model, provider, effort, host, harness) for the black-box commands | operational |
| `wiki_proposals.py` | durable candidate proposals (`_proposals/records/`) and separate immutable adjudications (`_proposals/adjudications/`); lists pending | available (unexercised) |
| `wiki_profiles.py` | instance profiles: `check` validates the active stack (unknown/retired profiles, weakening keys, slot conflicts) and enforces the rules active profiles tighten (`object-labels`, `relation-type`, `record-visibility`), `compose` prints the additive composition; profiles configure attention and may only make rules stricter | operational |
| `wiki_release.py` | release controller: a release manifest from a passing release profile and receipts | available (unexercised) |
| `sync_intake_registers.py` | after `wiki_state.py rebuild`: refreshes holdings counts, the three entry-page markers and (with `--accept-corpus-change`) the content-release corpus pin; dry run by default | operational |
| `repair_truncated_filenames.py` | restores source-record `filename` values cut at the first space to `basename(original_path)`; dry run by default, lists anything needing a human | operational |
| `instantiate.py` | stamps a new instance from the kit: record-ID prefix, corpus-state id, the three entry markers, optional `--profile` activation (validated before writing); refuses to reseed a populated instance | operational |
| `release_smoke.py` | fresh-wiki release check (CI job `fresh-wiki`): copies the kit's tracked files to a temp dir, instantiates a wiki, runs both validators, the four kernel gates and the census (`CENSUS CLEAN`), then re-instantiates and requires a byte-identical tree; names the first failing step; never writes in the repo | operational |
| `release_smoke_flow.py` | run by `release_smoke.py` inside the fresh wiki: ingest a file, retrieve its text, submit an enrichment revision, retrieve by the enrichment topic (non-evidence, chunk text only) and check annotation coverage; prints `FLOW OK` | operational |
| `report_holdings.py` | read-only 7-section census audit (counts, contradictions, proposals, claims, register staleness, mojibake, verdict); prints `CENSUS CLEAN` or `CENSUS DRIFT`; writes only to `_audits/runtime/` | operational |
| `retier_holdings.py` | migration tool for adopting the census: dry-run by default, `--apply` only on a clean tree and refuses on manifest/state disagreement | operational |
| `build_graph_index.py` | deterministic graph index (nodes, edges, resolved aliases) over frontmatter, wikilinks and relation participants into `_search/graph.db` — disposable, rebuildable; object labels and optional relation types (`relation_type`) indexed raw + normalized in dedicated non-evidence tables; participants resolve by record id in any instance prefix | operational |
| `context_pack.py` | governed context packer (CLI, also served read-only as the MCP tool `wiki_context_pack`): lexical hits plus label matches plus graph neighbourhood into ≤ 30 records / ≤ 16k tokens, each with a selection reason; an optional lens foregrounds labels, relation types and section order without changing membership or authority; active profiles add seed-label reasons and offer their suggested lenses, never applied; no model in retrieval | operational |
| `candidate_projection.py` | candidate object projection: eligible `object-create` proposals project into disposable `_search/candidate_projections.json` (visible + marked candidate in packs/search); never writes canonical zones; adjudication decides projection fate | operational |
| `report_labels.py` | read-only label audit over the graph index + projections (distinct counts, variants, namespaces, legacy-kind-derived, unlabeled, candidate usage, instance alias groups from `LABEL_ALIASES.json`); attention tool, never repairs | operational |
| `migrate_object_kinds.py` | legacy-`kind` migration toward labels + `legacy_kind`: dry-run default, `--apply` only on a clean tree, never automatic on populated instances | operational |
| `reconcile_runner.py` | incremental-reconciliation core: `plan --mode full|incremental --class RC-0…RC-4`, class-carrying `run-receipt.json`, exact-once verify, escalation to full on loss/>30% drift and to human above 3 conflicts; called by the reconcile/intake skills | operational |
| `evidence_audit.py` | candidate-layer audit against `proposal_schema.json`: a proposal whose `source_passage` cannot be verified is reported `rejected-audit`; never edits the queue | operational |
| `schema_drift_fixer.py` | derives path-derivable frontmatter fixes (filename, type/kind) as a `PATCH_MANIFEST`; leaves semantic fields for human adjudication | operational |
| `wiki_capture.py` (+ `capture/`) | governed multimodal capture: hash, dedupe, atomic store, state machine | operational |
| `ingest_file.py` (+ `gov_kernel/ingest.py`) | file ingest door: source record + text derivative, request_id idempotency, commit state | operational |
| `wiki_mcp_server.py` | governance MCP (stdio, UTF-8), profile-scoped: `--profile read` (default) = `wiki_read_text`, `wiki_get_record`, `wiki_search` (portable FTS5 floor + optional QMD over the collections in `qmd-collections-v1.1.0.json`), `wiki_resolve_id`, `wiki_get_source`, `wiki_state`, `wiki_context_pack`; `--profile capture` adds the capture tools and `wiki_propose` / `wiki_propose_from_capture` (immutable candidate records in `_proposals/records/`). No profile writes canonical records | operational |
| `export_interchange.py` | PROV-O JSON-LD, SKOS, TEI skeletons — derived views, never the record | available (unexercised) |
| `export_public.py` | sensitivity-reviewed public export OUTSIDE the repo | available (unexercised) |
| `run-semantic-benchmark.py` | QMD retrieval benchmark against an expected-path set (deterministic `--no-rerank`); the case set is instance data (`--config`), so a fresh kit has none to run | operational |
| `run_faithfulness_benchmark.py` | faithfulness evaluation loop: answer from retrieved records, then entailment-check each claim against the sources | available (unexercised) |
| `file-to-md/to_md.py` | converts pdf/docx/pptx/xlsx/html/epub to clean md with a provenance header — the derivative-extraction step of intake; OCR routing rules in `.claude/skills/wiki-file-to-md/SKILL.md` | operational |
| `check_research_spans.py` | citation-span audit over an external research quarantine | available (unexercised) |
| `create-backup.ps1` | Windows helper: zip backup of the repo to `Documents\Wiki-Backups` outside the repo (`-Destination` to change) | operational |
| `setup-after-clone.ps1` | Windows one-shot setup after cloning: Python dependencies, both validators and the governance gates; optional QMD search setup (`-SkipQmd`) and Obsidian Git plugin (`-SkipObsidianPlugin`) | available (unexercised) |
| `configure-search.ps1` / `refresh-search.ps1` / `search-wiki.ps1` / `verify-install.ps1` | Windows helpers: QMD config/refresh, verify-install, search wrapper; every QMD call scoped through `qmd_scope.py` (`configure-search.ps1` exercised end-to-end on an isolated index 2026-10-02; the others not yet) | available (unexercised) |
| `qmd_scope.py` (+ `qmd_scoped_update.mjs`) | Keeps every QMD operation inside this instance's own collections (names from `qmd-collections-v1.1.0.json`): scoped `update` / `embed`, `-c` flags for queries, and `check-owned` refusing a name another wiki already registered. The QMD index is machine-wide; bare `qmd update` / `qmd embed -f` would touch every wiki on the machine. Pinned by `tests/test_qmd_scope.py`; scoped update and the collision refusal exercised on an isolated index | operational |

The capture core, MCP server, and validators are instance-agnostic: IDs use
the instance prefix set by `instantiate.py`.

## 7. Closing rule

The archive must remain readable without Obsidian, searchable without one AI
provider, recoverable without chat history, and inspectable without trusting
a generated summary. Its procedures serve the works and sources; the works do
not exist to satisfy the procedures.
