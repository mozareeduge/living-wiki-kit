# Living Wiki Kit

![Living Wiki Kit — Build on what you know. Keep track of how you know it.](docs/launch/assets/hero.png)

**Turn documents, notes and conversations into a knowledge base that keeps growing.** Work with AI to connect ideas, find supporting sources and update your understanding without losing earlier versions or original material.

[See an example](#see-it-in-practice) · [Try the demo](#try-it) · [Create your own wiki](INSTANTIATE.md)

## See it in practice

Imagine you are trying to understand why customers abandon checkout. You have interview notes, a usability test and a colleague's correction. You want to find out what happened — and what you can actually conclude.

![Illustrated example: two observations, an AI suggestion, a correction and a revised reading.](docs/launch/assets/story.png)

The wiki can keep your interview and test notes intact, let AI suggest a possible explanation, and distinguish that suggestion from the observations themselves. When you clarify that the test changed two things at once, the correction becomes a new source. The current record changes; the earlier reading remains available.

[Explore the fictional example and its sources](docs/launch/specimen/README.md) · [Watch the illustrated walkthrough](docs/launch/assets/walkthrough.mp4)

## A place for work that keeps changing

![Capture, connect, question and revise — a continuous cycle grounded in preserved sources.](docs/launch/assets/lifecycle.png)

**Bring your material together.** Add documents, notes and other supported files. The kit preserves the original bytes and builds searchable records. You do not need to decide on a rigid classification before you begin.

**Make connections as you work.** A compatible AI agent can help identify subjects, propose relationships and develop notes. Uncertain ideas can remain visible as candidates rather than being presented as facts.

**Find out where an answer came from.** Follow a claim back to the source record, the relevant extracted passage and the original file. Search helps you find material; its ranking does not establish truth.

**Change your mind without losing your work.** Correct a record using your own words. The governed correction workflow preserves those words as a new source, records the previous wording and updates the current reading.

## Follow the evidence

![An answer can lead back to a record, a supporting passage and the preserved original; source authority stays explicit.](docs/launch/assets/trace.png)

The kit distinguishes original material, human confirmation and AI-generated interpretation. It records whether the owner has commented on, corrected or accepted a record. That means you can investigate a useful idea without confusing it with verified evidence.

Originals are protected by the kit's governance rules and SHA-256 integrity checks. A checksum detects changes to bytes; it does not establish that the source is true. Validators check system rules, not the truth of conclusions.

## Make it yours

| If you are working on… | Your wiki can help you… |
| --- | --- |
| A research project | Keep sources, evolving arguments and competing interpretations together. |
| A product or service | Revisit interview evidence, decisions and changing assumptions. |
| A creative work | Trace how sketches, rehearsals, influences and versions relate. |
| A long-running personal project | Pick up where you left off, even when the tools or conversations change. |

Each wiki is a separate repository. Its Markdown records, original files and Git history remain yours to inspect and maintain. You can read it in a text editor, explore it in Obsidian, or connect a compatible AI agent through MCP and local workflows. Different practices can bring different perspectives to the same material without rewriting its evidential status.

## Try it

**Explore the fictional Field demo.** From a clean local clone with Git, Python and the kit dependencies installed, choose a new destination:

```bash
python scripts/create_field_demo.py --destination ../living-wiki-demo
```

Open the resulting vault in Obsidian, enable the Living Wiki Field community plugin and follow `WALKTHROUGH.md`. The optional Field interface lets you explore records and their connections without a model running. See the [Field guide](tools/obsidian-living-wiki-field/README.md) for setup and limits.

**Start with your own material.** Follow the [Quickstart](QUICKSTART.md) and [Instantiate](INSTANTIATE.md) guides to create a separate private wiki. The [Windows setup guide](SETUP_GUIDE_WINDOWS.md) covers platform-specific setup. Use the [1.6.0 live intake and correction workflow](docs/black-box/DESIGN.md) and [agent operating rules](AGENTS.md) for current writes; older onboarding sections may describe earlier review workflows.

The kit is self-managed, not a hosted service. AI model and hosting costs depend on your setup. Remote HTTP writes remain restricted until authentication is available.

## How it works underneath

Living Wiki Kit implements a **living genetic archive** — an archive of how knowledge comes into being and changes. Stable objects and relations can exist before their classification is settled; profiles and lenses change what you pay attention to without silently changing authority. The record model, source integrity checks, validators, change ledger and rebuildable search support the workflow.

[System design](SYSTEM_DESIGN.md) · [Semantic model](00-system/policies/SEMANTIC_MODEL.md) · [Retrieval model](00-system/policies/RETRIEVAL_MODEL.md) · [AI workflow](GPT_WORKFLOW.md) · [Search guide](SEARCH_GUIDE.md) · [Changelog](CHANGELOG.md)

### Kit state

This repository is the empty reusable kit. Each instantiated wiki holds its own content.

Current corpus snapshot: `wiki-corpus-empty`
Registered source artifacts: 0
Artifacts held: 0

Live truth: `00-system/registers/CORPUS_STATE.json` and `MATERIALS_INDEX.jsonl`. Refresh the entry markers in the same change as the registers.

Kit version: `1.6.0`. Run `python scripts/validate_repo.py --full` and, for populated instances, `python scripts/validate_content_release.py`; see the system design for the kernel gates. Keep the governance invariants in `SYSTEM_DESIGN.md` §5 intact when instantiating a wiki, read alongside the 1.6.0 changes. Consult the repository's published licensing terms when available.
