---
name: intent-statement
description: >-
  Vijay Kumar's Intent Statement method (101 Design Methods, 1.14): turn innovation opportunities
  into one committed, sharable statement of where a product effort intends to head. Step 5 and the
  convergence point of a five-skill toolkit: ingests whatever upstream outputs exist (Initial
  Opportunity Map, Convergence Map, Trends Matrix, Buzz Report, a PM brief) and runs on PM input
  alone when none do. Takes a point of view and frames the intent with the book's rationale
  (Problem / Audience / Failures / New Value / Opportunity / Risk), framing questions, and
  Limitations / Intentions / Aspirations, rendered as a self-contained HTML page in the toolkit's
  house style. Use whenever the user asks for an "intent statement," wants to commit a direction or
  point of view from a set of opportunities, wants to turn a convergence map, opportunity map,
  trends matrix, or scan into a statement of intent, or references method 1.14 or "Sense Intent."
---

# Intent Statement

## What this does

The Intent Statement (Kumar, *101 Design Methods*, method 1.14) is the deliverable that closes out "Sense Intent" mode: it takes the innovation opportunities other methods surfaced and commits them into one clear, sharable statement of where the effort intends to head. The classic worked example in the book is the Institute of Design / CeaseFire Chicago project, where the team framed their intent as *bridging the communication gap between low-risk and high-risk groups* — backed by a six-part rationale card (Problem, Audience, Failures, New Value, Opportunity, Risk).

The statement is deliberately preliminary — a strong initial position to be reframed as the work proceeds, not a locked contract. Its job is to build shared understanding and support for the effort: a good one presents a clear rationale for the work that follows.

This skill runs the PM through the method end to end: review the candidate opportunities from upstream work, scope them, take a point of view, frame the intent, and render the whole thing as a page the PM can drop into a deck, doc, or Slack message. It is the **convergence point** of the 101 Design Methods toolkit. Step 1 of the book's method is literally "review innovation opportunities identified by other methods," so it's designed to ingest the output of every skill that runs before it (see the sequence below).

## Where this sits in the toolkit

This skill is one of five *101 Design Methods* skills that chain together. Each one reads what the earlier ones produced, and each still runs on PM input alone.

| Step | Skill | Reads, when available | Hands forward |
|---|---|---|---|
| 0 | PM brief (an input, not a skill) | n/a | Product, users, market, the decision, horizon, exclusions |
| 1 | Buzz Report (1.1) | PM brief, prior Buzz Reports | Sourced signals with verdicts, patterns, tensions, the assumption ledger, Act now / Watch |
| 2 | Trends Matrix (1.9) | Buzz Report, PM brief | Trend statements by force, signal strengths, insight overlays, the decision |
| 3 | Convergence Map (1.10) | Buzz Report, PM brief | Topics, overlaps, and opportunities with deep dives |
| 4 | Initial Opportunity Map (1.12) | Trends Matrix, Buzz Report, Convergence Map, PM brief | Two dimensions, placed participants, opportunity spaces |
| 5 | Intent Statement (1.14) | Any of steps 1 to 4, PM brief | One committed intent and its rationale |

**This skill is step 5, the end of the chain.** It reads any of steps 1 to 4 and a PM brief, and needs none of them: with nothing upstream, the PM describes or pastes the candidate opportunities. Nothing downstream reads its output. When an upstream artifact changes (a new Buzz Report cycle, a re-placed opportunity map), re-run it so the intent keeps tracking the evidence.

**Steps 2 and 3 are parallel.** Each depends only on the Buzz Report and each feeds the Opportunity Map, so neither waits for the other. Default to book order (1.9, then 1.10) when the PM has no preference. Either order works, because nothing reads the matrix until step 4. If the sibling already exists when one of them runs, its sourced items can be borrowed as extra seeds, but it is never a prerequisite.

**Every upstream input is optional.** With nothing upstream, run the workflow below on PM input plus your own research. The sequence gets the most out of each step; it is not a dependency. When an upstream artifact does exist, ingest it rather than re-asking or re-researching what it already answers, and carry its source URLs through unchanged so each citation still resolves to the primary source rather than to the artifact.

**Finding upstream artifacts.** Check files the PM uploaded or pasted this session, then artifacts produced earlier in this session, then project knowledge. Recognize each by its shape:

- **PM brief:** free-form Markdown or a document describing the product, who it serves, the market, and the decision. Treat its content as PM input (`source_url: null`, or basis `"PM input"`).
- **Buzz Report:** Markdown that opens `# Buzz Report` and carries `## Signals`, `## Synthesis`, and `## Sources`. Older cycles may use earlier vocabulary (crossing trends; confirmed, rejected, or inverted assumptions; transferable mechanics). Read those as the same fields: a crossing trend is a high-relevance signal or pattern, confirmed and rejected map to supported and falsified, an inverted assumption is one restated so the scan could falsify it, and a transferable mechanic is an outside-domain signal.
- **Trends Matrix:** the `MATRIX_DATA` JSON from the matrix's Download JSON button, or the HTML page itself, where the same object sits in `<script type="application/json" id="matrix-data">` (pages built from the earlier template hold it between the `/*__MATRIX_DATA__*/` and `/*__END_MATRIX_DATA__*/` markers). Prefer the downloaded JSON, since it carries the PM's in-browser edits.
- **Convergence Map:** a `spec.json` with `topics`, `overlaps`, and `opportunities`.
- **Initial Opportunity Map:** a `spec.json` with `dimensions`, `participants`, and `opportunity_spaces`.

If several versions of one artifact exist, use the newest and treat its date as the freshness line. If it's unclear whether a file is the right input, ask the PM in one line rather than guessing.

## Sourcing model: chain from upstream, then commit

The point of this method is *commitment*, not fresh research. The raw material almost always already exists in the artifacts the upstream skills produced. Pull in whatever exists — all sources are optional — then do the harder work of taking a stance. Each source maps cleanly onto parts of the deliverable:

- **Initial Opportunity Map (`spec.json` from `initial-opportunity-map`)**: the richest input. Its `opportunity_spaces[]` (`headline` / `text` / `deep_dive` / `source_url`) are white-space opportunities already placed against strategic axes — near one-to-one candidate opportunities (tag `origin: "Opportunity Map"`). Its `opportunities_summary` seeds the framing, and its `dimensions` (the two strategic axes and their narratives) are excellent raw material for the **point of view** — they already name the tensions the effort must take a position on.
- **Convergence Map (`spec.json` from `convergence-map`)**: read its `opportunities` (each `text` / `headline` / `deep_dive` and `related_topics`) and `opportunities_summary`: ready-made candidates (tag `origin: "Convergence Map"`). Convergence opportunities carry no URL of their own, so to keep citations, find the overlap whose `topics` match the opportunity's `related_topics` and carry the strongest primary `source_url` among that overlap's `items` onto the candidate. Other URLs from the overlap can go on the framework slots they support.
- **Trends Matrix (`MATRIX_DATA` JSON, or the "Download JSON" export, from `trends-matrix`)**: its **`insights[]` overlays** are the highest-value input here — each is already a cross-cutting "so what" tied to a decision, which is close to a point of view; and its `decision` field states the decision the matrix was built to inform. Strong-signal trends (`signal: "strong"`) feed the **Problem** and **New Value** rationale and the "reviewed" list (tag `origin: "Trends Matrix"`). Map its citation model straight across: a trend with `source` + `sourceUrl` becomes a `{text, source_url}` object; a trend with only a `basis` label (`"inference"`, `"PM input"`, `"analogy: …"`) stays unmarked (`source_url: null`).
- **Buzz Report (Markdown, Word, or HTML; prefer the Markdown)**: read its **Roadmap implications**, **Assumption ledger**, **Patterns**, and **Signals in tension**. Act now items are strong candidates (tag `origin: "Buzz Report"`), each carrying the URL of the signal it rests on; Watch items belong in "reviewed but not chosen" or in Aspirations. Falsified assumptions are ready-made **Failures** material (why the obvious approach fell short), and Signals in tension feed **Risk**. Older cycles use earlier vocabulary: confirmed crossing trends are strong candidates, rejected ones belong in "reviewed but not chosen," inverted assumptions read like falsified ones, and transferable mechanics are outside-domain material for **New Value**.
- **PM brief**: who the product serves, and who it explicitly doesn't, feeds **Audience**; stated constraints and exclusions feed **Limitations**; the decision it names is the question the intent has to answer. Everything from it is PM input (`source_url: null`, tag `origin: "PM input"`).
- **PM interview**: the PM can also just describe or paste opportunities directly (tag `origin: "PM input"`). No upstream file is required.
- Don't fabricate. Anything the PM or an upstream method supplies is used as-is. If you add a supporting fact from the web, it needs a real `source_url`. An honestly thin rationale beats an invented one.

The deliverable is one **committed** paragraph plus its rationale — resist hedging. "There could be synergy" is not an intent statement; "We will become the layer that turns unreliable demand into reliable revenue" is.

## Workflow

### Step 1 — Review the opportunities (chain from upstream)

Find and read the upstream material. Ask the PM which of these exists (any, all, or none):

1. An **Initial Opportunity Map** `spec.json`? Read its `opportunity_spaces[]`, `opportunities_summary`, and `dimensions`.
2. A **Convergence Map** `spec.json`? Read its `opportunities` and `opportunities_summary`.
3. A **Trends Matrix** (its `MATRIX_DATA` / Download-JSON export)? Read its `insights[]` overlays, its `decision`, and the strong-signal trends.
4. A **Buzz Report**? Read its Roadmap implications, Assumption ledger, Patterns, and Signals in tension (older cycles: crossing trends and confirmed, rejected, or inverted assumptions).
5. A **PM brief**? Read its audience, exclusions, constraints, and the decision it names.
6. Anything else: opportunities the PM wants to add from their own knowledge?

If none of these exist, say so in one line and run on PM input: ask the PM to describe or paste the opportunities they're weighing, then continue from Step 2 exactly as you would with upstream material.

Assemble every candidate opportunity into a single list, each tagged with where it came from (`Opportunity Map`, `Convergence Map`, `Trends Matrix`, `Buzz Report`, or `PM input`). Don't discard the non-chosen ones — showing what was considered and set aside is part of what makes an intent statement credible. If several artifacts surface the same opportunity, keep one entry and tag it with the strongest source (a placed white-space opportunity from the Opportunity Map outranks a raw trend).

### Step 2 — Scope the opportunities (Limitations / Intentions / Aspirations)

Opportunities can be boundless in early exploration. Bound them with the book's clarity framework:

- **Limitations** — what are the constraints? (technical, regulatory, organizational, "we integrate not replace", etc.)
- **Intentions** — what should be the goals? (the committed bets)
- **Aspirations** — what would be nice to have? (the stretch/moat ambitions)

### Step 3 — Take a point of view

This is the hard part and the reason the method exists. Discuss the candidates and pick the position worth planting a flag on. Which opportunities can be built into a strong initial stance? Write a short (2–4 sentence) `point_of_view` narrative that names the stance and, crucially, what it de-prioritizes — a real point of view is defined as much by what it says no to. If an Initial Opportunity Map fed in, its two `dimensions` are the natural scaffold for this: a point of view is essentially a committed corner of that 2×2 (e.g. "we play the intangible/non-financial white space, not the crowded tangible/financial corner"). A Trends Matrix `insight` overlay often already reads as a stance — sharpen it into a commitment rather than restating it.

### Step 4 — Frame the intent (five questions)

Answer the book's five framing questions so stakeholders share one understanding:

1. Who is the customer?
2. What are their needs?
3. What are the opportunities?
4. What new values can be created?
5. What are the risks?

Then fill the six-part rationale that heads the deliverable (this is the CeaseFire card):

- **Problem** — the change in thinking/approach the effort is really about.
- **Audience** — who it prioritizes (and, if it matters, who it deliberately doesn't).
- **Failures** — why prior approaches to this problem fell short.
- **New Value** — the new idea or reframe that makes this different.
- **Opportunity** — the concrete opening to act on.
- **Risk** — the honest downside / what could go wrong.

### Step 5 — State the intent

Draft the `statement`: one committed paragraph (a few sentences) that captures the intent in clear, easy-to-understand, sharable form. This is the hero of the page. It should read as a decision, not a summary of options.

### Step 6 — Build the spec and render

Assemble everything into the JSON structure below, then render the page. The renderer ships with this skill at `scripts/render_intent_statement.py`, relative to the folder holding this `SKILL.md`. Run it as is, by its full path; don't rewrite it. Use `python` if `python3` isn't available.

```
python3 scripts/render_intent_statement.py spec.json intent-statement.html
```

Save the `spec.json` alongside the HTML — it's the editable source if the PM wants to tweak wording later without redoing the thinking.

Citations are automatic: any item carrying a `source_url` gets a numbered `[N]` marker that links down to a de-duplicated "Sources" list at the end of the page. PM-supplied items (`source_url: null`) stay unmarked, which is what visibly separates researched claims from the PM's own judgment. Carry the `source_url`s through from every upstream artifact (for Convergence Map opportunities, from the matching overlap's items) so their citations survive into the intent statement.

**House style.** This page is one of five toolkit pages (Buzz Report, Trends Matrix, Convergence Map, Initial Opportunity Map, Intent Statement) that share one look. The renderer's `TOOLKIT HOUSE STYLE v1` block holds the tokens, type scale, layout, shared components (kicker, title, framing cards, section headers, cards, tags, citation markers, the Sources list, the footer), theme toggle, and print rules, and it is identical in all five renderers. This page adds only its own visualization CSS after it. Don't restyle shared elements in one skill: a change to the family look goes into that block in all five at once, as the toolkit's house style guide describes. The reader's light or dark choice is stored under one key, so it carries from page to page.

### Step 7 — Walk through it with the PM

Hand over the HTML. Read the committed statement back in your own words and name the one or two candidates it chose over the rest. Ask whether the point of view is sharp enough and whether the risk is honest — an intent statement with a toothless risk usually means the stance isn't committed. This is meant to be reframed as the work proceeds, not delivered as a one-shot.

### Step 8: Close the loop

Ask the PM to save `spec.json` and the HTML to project knowledge. When an upstream artifact changes (a new Buzz Report cycle, a Trends Matrix edit, a re-placed opportunity), re-run this step against the new inputs and note in the walkthrough what moved, since an intent that no longer matches its evidence quietly stops being a decision.

## Spec schema

```json
{
  "title": "Short title for the effort",
  "subtitle": "One line on scope / horizon",
  "kicker": "INTENT STATEMENT · METHOD 1.14",

  "statement": "The committed intent — one paragraph (a few sentences). The hero of the page (Step 5).",

  "point_of_view": "2–4 sentences naming the stance and what it de-prioritizes (Step 3). Optional but strongly recommended.",

  "framework": {
    "problem":     "string OR {\"text\": \"...\", \"source_url\": \"...\"}",
    "audience":    "string OR {text, source_url}",
    "failures":    "string OR {text, source_url}",
    "new_value":   "string OR {text, source_url}",
    "opportunity": "string OR {text, source_url}",
    "risk":        "string OR {text, source_url}"
  },

  "framing": {
    "customer":      "Who is the customer?",
    "needs":         "What are their needs?",
    "opportunities": "What are the opportunities?",
    "new_values":    "What new values can be created?",
    "risks":         "What are the risks?"
  },

  "clarity": {
    "limitations": ["constraint", {"text": "...", "source_url": "..."}],
    "intentions":  ["goal", "goal"],
    "aspirations": ["stretch ambition"]
  },

  "sources_considered": [
    {
      "text": "The candidate opportunity, one sentence.",
      "origin": "Opportunity Map | Convergence Map | Trends Matrix | Buzz Report | PM input",
      "chosen": true,
      "source_url": null
    }
  ]
}
```

Notes:
- Every `framework` slot and every `clarity` item may be a plain string or a `{text, source_url}` object — use the object form whenever the claim came from the web or from an upstream method's own citation.
- `origin` on each `sources_considered` item is tagged in the rendered page with a color: Convergence Map (blue), Opportunity Map (teal), Trends Matrix (violet), Buzz Report (amber), PM input (green). Any other value renders gray. `chosen: true` items get a "CHOSEN" badge and are highlighted — these are the opportunities the statement commits to.
- Any section left empty (no `point_of_view`, no `framing`, empty `clarity`, no `sources_considered`) is simply omitted from the page, so a quick intent statement can be just `statement` + `framework`.

## Output

One self-contained, shareable HTML file per intent statement: the committed statement, its six-part rationale, the point of view, the framing Q&A, the Limitations/Intentions/Aspirations scoping, the opportunities reviewed (tagged by origin, chosen ones highlighted), and an auto-generated Sources list. No external dependencies. It carries a light and a dark theme (default follows the reader's system, with a toggle) and a print stylesheet for static hand-off. Save the `spec.json` alongside it as the editable source. If the PM later wants a deck or Word version of the same content, that's a separate ask (the pptx/docx skills cover those formats).
