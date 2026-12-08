<h1 align="center">
  <img src="docs/launch/assets/hero.png" width="100%" alt="Living Wiki Kit — Build on what you know. Keep track of how you know it.">
</h1>

<p align="center">
  <strong>Turn documents, notes and conversations into a wiki you keep building with AI.</strong><br>
  Connect ideas, trace every answer back to its source, and change your mind without losing what came before.
</p>

<p align="center">
  <a href="#see-it-in-practice"><strong>See an example</strong></a>
  &nbsp;·&nbsp;
  <a href="#try-it"><strong>Try the demo</strong></a>
  &nbsp;·&nbsp;
  <a href="INSTANTIATE.md"><strong>Create your own wiki</strong></a>
</p>

<p align="center">
  <sub>Self-managed kit · Markdown + Git · Opens in Obsidian · Works with AI agents over MCP · Version 1.6.0</sub>
</p>

<br>

## See it in practice

You are trying to understand why customers abandon checkout. You have an interview, a usability test, and later your own note correcting an early reading. You want to know what happened — and what you can actually conclude.

<img src="docs/launch/assets/story.png" width="100%" alt="Illustrated example: an interview and a test, an AI suggestion that is later struck through, the owner's correction, and the current reading: completion followed both changes, the cause is unknown.">

The wiki keeps the interview and test notes exactly as they were. AI can suggest an explanation, and that suggestion stays marked as a suggestion, separate from what was observed. When you point out that the test changed two things at once, your words become a new source: the current reading changes, and the earlier one is still there to read.

<a href="docs/launch/assets/walkthrough.mp4"><img src="docs/launch/assets/walkthrough.gif" width="100%" alt="Illustrated walkthrough of the checkout example, from the first question to the revised reading. Click to open the 30-second video."></a>

<p align="center">
  <a href="docs/launch/specimen/README.md"><strong>Explore the fictional example</strong></a> — its three source files, the records built from them, and a small checker for their fingerprints
  <br>
  <a href="docs/launch/assets/walkthrough.mp4">Watch the 30-second walkthrough</a> <sub>(an illustration, not a recording of the software)</sub>
</p>

## A place for work that keeps changing

<img src="docs/launch/assets/lifecycle.png" width="100%" alt="Bring material, connect ideas, ask and trace, revise — a continuous cycle on top of preserved originals and recorded history.">

| What you do | What the kit does |
| --- | --- |
| **1 · Bring your material** | Keeps the original file byte-for-byte and builds searchable records from it. No fixed categories to choose first. |
| **2 · Connect ideas** | Lets a compatible AI agent propose subjects and relationships. Uncertain ideas stay visible as *candidates*, not facts. |
| **3 · Ask and trace** | Every answer leads back to its record, the exact passage and the original file. Search finds material; its ranking is not proof. |
| **4 · Revise** | Say what is wrong in your own words. Your correction is kept as a new source, the old wording is recorded, and the current reading updates. |

## Follow the evidence

<img src="docs/launch/assets/trace.png" width="100%" alt="An answer leads back to a record, a supporting passage and the preserved original file. A trace supports inspection; it does not prove a conclusion.">

The kit keeps three kinds of material apart: **original sources**, **your own confirmations and corrections**, and **AI interpretation**. Each record says whether you have commented on it, corrected it or accepted it — so a useful idea can be explored without being mistaken for evidence.

> [!NOTE]
> **What the checks can and cannot tell you.** Originals carry a SHA-256 fingerprint, so any change to their bytes is detected — but a matching fingerprint does not make a source true. The validators check that the wiki follows its own rules, not that its conclusions are right.

## Make it yours

| If you are working on… | Your wiki can help you… |
| --- | --- |
| **A research project** | Keep sources, evolving arguments and competing interpretations together. |
| **A product or service** | Revisit interview evidence, decisions and changing assumptions. |
| **A creative work** | Trace how sketches, rehearsals, influences and versions relate. |
| **A long-running personal project** | Pick up where you left off, even when your tools or conversations change. |

Every wiki is its own repository of Markdown files, original sources and Git history — readable in any text editor, explorable in Obsidian, and open to a compatible AI agent through MCP. You can look at the same material through the lens of a different practice without changing what counts as evidence.

## Try it

You need **Git**, **Python 3** (the kit is tested on 3.12) and, to browse the result, **[Obsidian](https://obsidian.md)**. On Windows, the [Windows setup guide](SETUP_GUIDE_WINDOWS.md) walks through installing each one.

**1. Get the kit and its dependencies**

```bash
git clone https://github.com/mozareeduge/living-wiki-kit.git
cd living-wiki-kit
python -m pip install -r requirements.txt
```

**2. Build the fictional demo wiki** in a new folder next to the kit

```bash
python scripts/create_field_demo.py --destination ../living-wiki-demo
```

**3. Open it.** In Obsidian choose *Open folder as vault* → `living-wiki-demo`. When Obsidian asks, trust the vault so the bundled **Living Wiki Field** plugin can start, then open `WALKTHROUGH.md`. Field lets you explore records and their connections without any AI model running. See the [Field guide](tools/obsidian-living-wiki-field/README.md) for setup and limits.

**Ready for your own material?** The [Quickstart](QUICKSTART.md) takes you from an empty kit to your first checked intake in about ten minutes; [Instantiate](INSTANTIATE.md) covers creating a separate, private wiki in detail.

> [!IMPORTANT]
> This is a kit you run yourself, not a hosted service. Any AI model or hosting costs depend on your own setup. The optional HTTP server is read-only for remote clients until sign-in is available.

## How it works underneath

Living Wiki Kit implements a **living genetic archive**: an archive of *genesis* — how knowledge comes into being and changes, not only where it ended up. Objects and relations can exist before anyone has settled what kind they are. Profiles and lenses change what you pay attention to without quietly changing what counts as evidence. Underneath sit the record model, source fingerprints, validators, a change ledger and a search index that can always be rebuilt.

| Read next | For |
| --- | --- |
| [System design](SYSTEM_DESIGN.md) | What the system is, why, and the rules it never breaks |
| [Live intake and correction (1.6.0)](docs/black-box/DESIGN.md) | How material goes live and how corrections are applied in place |
| [Semantic model](00-system/policies/SEMANTIC_MODEL.md) · [Retrieval model](00-system/policies/RETRIEVAL_MODEL.md) | How records relate, and how answers are found and ranked |
| [Search guide](SEARCH_GUIDE.md) · [AI workflow](GPT_WORKFLOW.md) | Asking questions; using a cloud model as an author, safely |
| [Agent rules](AGENTS.md) | The rules every AI agent working in a wiki inherits |
| [Changelog](CHANGELOG.md) | What changed in each version |

<details>
<summary><strong>Kit state and maintainer notes</strong></summary>

<br>

This repository is the empty, reusable kit. Each wiki made from it holds its own content.

Current corpus snapshot: `wiki-corpus-empty`
Registered source artifacts: 0
Artifacts held: 0

Live truth: `00-system/registers/CORPUS_STATE.json` and `MATERIALS_INDEX.jsonl`. Refresh the entry markers in the same change as the registers.

Kit version: `1.6.0`. Run `python scripts/validate_repo.py --full` and, for populated instances, `python scripts/validate_content_release.py`; see the system design for the kernel gates. Keep the governance invariants in `SYSTEM_DESIGN.md` §5 intact when instantiating a wiki, read alongside the 1.6.0 changes. Some older onboarding sections still describe the earlier review-before-live workflow; for current writes follow `docs/black-box/DESIGN.md` and `AGENTS.md`.

</details>

**License:** no license has been published for this repository yet.
