---
name: trends-matrix
description: >-
  Build an interactive Trends Matrix (Kumar, 101 Design Methods, 1.9) with a product manager
  through a guided interview: learn the product, market, decision, and time horizon, then pre-fill
  the matrix with researched, cited trend statements the PM confirms, edits, or cuts. Produces an
  editable HTML matrix with signal-strength ratings and cross-cutting insight overlays, plus its
  JSON. Step 2 of a five-skill toolkit: builds on a Buzz Report when one exists, turning its signals
  into sourced trend statements instead of re-researching, and runs on PM input alone when none
  does. Its output feeds the Initial Opportunity Map and Intent Statement. Use whenever a PM or
  strategist wants to map trends, forces of change, or "what's shifting in our market," run a
  trends or foresight exercise, or asks for a trends matrix or STEEP/PEST-style analysis, even
  without naming the method. Also use for "where is our market heading" or "what should we watch
  for over the next few years."
---

# Trends Matrix

## What this is and why the interview matters

A Trends Matrix summarizes the forces of change shaping a domain so a team can see, at a glance, what's
shifting and what it means for their decisions. Rows are **forces of change** (Technology, Business,
People, Culture, Policy). Columns are the **aspects of the project** the PM cares about, or a time frame
(formerly / currently / emerging). Each cell holds short **trend statements**. The real payoff is the last
step: standing back to see patterns across cells and turning them into **insight overlays** that speak to
the PM's actual decision.

The method was built for a facilitated group in a room. A solo PM doesn't have that room. So this skill
plays two roles the group used to play: the **researcher** who comes to the session with candidate trends
already gathered, and the **facilitator** who asks sharp questions and pushes back on lazy thinking. You do
the legwork; the PM supplies judgment and domain truth. That division is the whole point. A PM staring at a
blank 5×3 grid produces generic filler, but a PM reacting to specific, researched candidates produces
something real.

**The failure mode to design against:** flattening live signals into a list of vague, could-apply-to-anyone
trends ("AI is becoming more important," "users want personalization"). A trend statement earns its place
only if it's specific enough that a competitor's matrix might *not* contain it. Guard this at every step.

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

**This skill is step 2, parallel with the Convergence Map (step 3).** It reads a Buzz Report and a PM brief when they exist, and can borrow from a Convergence Map that already exists. Its `MATRIX_DATA` JSON feeds the Initial Opportunity Map, where the insight overlays and strong trends become the 2x2's two dimensions, and the Intent Statement, where the overlays shape the point of view and the strong trends feed Problem and New Value.

**Steps 2 and 3 are parallel.** Each depends only on the Buzz Report and each feeds the Opportunity Map, so neither waits for the other. Default to book order (1.9, then 1.10) when the PM has no preference. Either order works, because nothing reads the matrix until step 4. If the sibling already exists when one of them runs, its sourced items can be borrowed as extra seeds, but it is never a prerequisite.

**Every upstream input is optional.** With nothing upstream, run the workflow below on PM input plus your own research. The sequence gets the most out of each step; it is not a dependency. When an upstream artifact does exist, ingest it rather than re-asking or re-researching what it already answers, and carry its source URLs through unchanged so each citation still resolves to the primary source rather than to the artifact.

**Finding upstream artifacts.** Check files the PM uploaded or pasted this session, then artifacts produced earlier in this session, then project knowledge. Recognize each by its shape:

- **PM brief:** free-form Markdown or a document describing the product, who it serves, the market, and the decision. Treat its content as PM input (`source_url: null`, or basis `"PM input"`).
- **Buzz Report:** Markdown that opens `# Buzz Report` and carries `## Signals`, `## Synthesis`, and `## Sources`. Older cycles may use earlier vocabulary (crossing trends; confirmed, rejected, or inverted assumptions; transferable mechanics). Read those as the same fields: a crossing trend is a high-relevance signal or pattern, confirmed and rejected map to supported and falsified, an inverted assumption is one restated so the scan could falsify it, and a transferable mechanic is an outside-domain signal.
- **Trends Matrix:** the `MATRIX_DATA` JSON from the matrix's Download JSON button, or the HTML page itself, where the same object sits in `<script type="application/json" id="matrix-data">` (pages built from the earlier template hold it between the `/*__MATRIX_DATA__*/` and `/*__END_MATRIX_DATA__*/` markers). Prefer the downloaded JSON, since it carries the PM's in-browser edits.
- **Convergence Map:** a `spec.json` with `topics`, `overlaps`, and `opportunities`.
- **Initial Opportunity Map:** a `spec.json` with `dimensions`, `participants`, and `opportunity_spaces`.

If several versions of one artifact exist, use the newest and treat its date as the freshness line. If it's unclear whether a file is the right input, ask the PM in one line rather than guessing.

## Workflow

Run these phases in order. Phase 0 decides how much of the rest is confirmation and how much is fresh
work. Don't skip the interview to get to the grid faster; the interview is what makes the grid worth
anything.

### Phase 0: Ingest upstream work

Look for a Buzz Report and a PM brief (see *Finding upstream artifacts* above). If neither exists, say so
in one line and go to Phase 1. The full workflow below is the standalone path, and it needs nothing else.

**From a Buzz Report**, carry these across instead of redoing them:

| Buzz Report field | Becomes in the matrix |
|---|---|
| Driving question | `decision` (confirmed in Phase 1) |
| Product or area in the title, and the horizon from intake | `project` and `horizon` |
| Each signal's What and Source | A candidate trend statement, with `source` set to the publisher and `sourceUrl` set to the signal's URL, unchanged |
| Each signal's Verdict reasoning | That trend's `implication` |
| `Domain: OUTSIDE` | A peripheral trend, which counts toward the outside-domain requirement in Phase 3 |
| `(weakly sourced)` | Signal strength capped at `weak` |
| Watch items | `weak` watch-item trends |
| Assumption ledger | Phase 2's starting set |
| Patterns and Signals in tension | Candidate insight overlays, re-tested in Phase 5 |

Converting a signal into a trend statement takes judgment, not copying:

- **A signal is evidence; a trend is the direction it evidences.** "A named company launched X in
  March" is the signal. The trend statement names who is moving, which way, and what that changes. The
  signal's URL becomes the citation for that statement.
- **Several signals can support one trend.** Write it once and cite the strongest primary source among
  them, mentioning the others in the implication only if they change the read.
- **Strength comes from evidence, not relevance.** A Buzz verdict says how much a signal matters to the
  question; a matrix signal strength says how established the shift is. A high-relevance signal can
  still be a weak trend. Rate `strong` only when a primary source or two independent sources show the
  shift already reshaping behavior.
- **Place each trend** in the force row it belongs to and the column it bears on. A signal that bears on
  two columns becomes two trends only when the implication differs between them.
- **Leave behind what doesn't bear on the decision.** Low-relevance verdicts stay in the report.

**From a PM brief:** the product, segment, and stated exclusions feed Phase 1. Lists in the brief that
read as aspects (channels, product areas, user types, comparison columns) are strong candidates for the
matrix columns. Its claims are PM input: `basis: "PM input"` with no URL.

**From a Convergence Map, if one already exists** (the optional sibling): its topic trends and
innovations can seed cells, with `source_url` carried over as `sourceUrl` and null-URL items given
`basis: "PM input"`. Don't turn its topics into rows; rows stay forces of change.

**Freshness.** The report's date is the freshness line. If it's more than a cycle old, or the horizon has
moved, Phase 3 researches forward from that date.

Before Phase 1, tell the PM in two or three lines what came across: how many trends were seeded, how many
are cited, and which cells are still empty.

### Phase 1: Intake interview

If Phase 0 seeded the matrix, this phase is confirmation: show the proposed project, decision, horizon,
rows, and columns, and ask only what upstream didn't answer. Otherwise, learn enough to research well and
to set the matrix dimensions. Ask a few questions at a time, not a wall of them. If an interactive
option/button tool is available in this environment, use it for the choice-style questions; otherwise ask
conversationally. Cover:

1. **The product and its job.** What is it, who uses it, what problem does it solve?
2. **The market / category.** Who competes, and what's the PM's read on where it's heading?
3. **The decision this feeds.** A roadmap? A bet? A repositioning? This is the North Star: every insight
   overlay at the end must speak to it. If the PM can't name a decision, help them name one; a trends
   matrix with no decision behind it becomes trivia.
4. **Time horizon.** 12 months reads very differently from 5 years. It sets how emergent the trends should be.
5. **The columns.** Offer the two standard framings and let the PM pick:
   - **Aspects** of the product/market they want to track (e.g. user types, product areas, jobs-to-be-done,
     parts of the funnel). Best when they want to compare where change is landing.
   - **Time** (formerly / currently / emerging). Best when they want to see trajectory and momentum.
   Suggest 3–4 concrete columns based on what they told you rather than making them invent from scratch.
6. **Rows.** Default to the book's five forces (Technology, Business, People, Culture, Policy). If the PM's
   world has an obvious sixth force (e.g. Environment/Sustainability for a physical-goods company), offer it.
   Don't pad: five strong rows beat seven thin ones.

Before moving on, restate the setup in one line: *"Rows = these five forces, columns = these aspects,
horizon = X, in service of decision Y."* Get a nod.

### Phase 2: Sharpen assumptions

If a Buzz Report's assumption ledger came across, start from it instead of eliciting from scratch.
Supported assumptions are working beliefs the matrix can build on. Falsified ones are already findings,
and often belong in the grid as a trend running the opposite way. Open ones are the ones worth
pressure-testing here. Ask only whether the PM has picked up new assumptions since the report, and
sharpen those.

Otherwise, ask the PM for the two or three assumptions they're carrying into this: beliefs about the market
they treat as settled. Then pressure-test them briefly. A lazy assumption ("our users hate change") quietly
steers every trend you'll seed, so surface it now. If an assumption is vague or unfalsifiable, say so and
help sharpen it into something a trend could actually confirm or contradict. This is a short step, but
skipping it lets hidden beliefs masquerade as findings later.

### Phase 3: Research and seed the matrix (heavy)

Start from whatever Phase 0 seeded. Research fills gaps rather than redoing the scan: look first at
empty cells (the Policy and Culture rows are the ones a product-focused scan most often leaves thin), then
at anything newer than the report's date. With nothing seeded, this phase does all the research.

This is where you do the group's homework. **Seed generously**: aim for 1–3 candidate trend statements in
most cells, more in the rows most alive for this domain. The PM will edit down; an over-full first draft is
far more useful than a sparse one, because reacting is easier than generating.

**Ground the trends in research, and cite every one that is.** Search the web for current signals in this
domain and its forces (real launches, funding, regulation, behavioral shifts, cultural moves) and turn
what you find into trend statements. Prefer specific, sourced, recent signals over things you could have
written from memory years ago.

Every trend that comes from research **must carry a real source**: a short `source` label *and* a working
`sourceUrl`. This is the difference between a foresight tool and a set of assertions the PM has to take on
faith. A PM defending a roadmap needs to click through to the evidence. Two rules make this trustworthy:

- **Only cite URLs that actually came from your search results or from an upstream artifact.** Never
  attach a plausible-looking link you didn't retrieve, never reconstruct a URL from memory, and never
  dress up a guess as a citation. A fabricated source is far worse than none: it destroys the PM's trust
  in the whole matrix and can't be caught by reading. If web search isn't available in the session, say
  so and seed from reasoning instead, clearly marked (see next point); don't invent links to compensate.
- **If a trend isn't from a cited source, label it as inference; don't fake a source.** Trends that come
  from your own reasoning, an analogy from another domain, or the PM's knowledge are legitimate and
  valuable, but they are not research. Leave `sourceUrl` empty and set a short `basis` label so the
  epistemic status is visible: `"inference"`, `"PM input"`, `"analogy: finance"`, etc. The page renders
  sourced trends as clickable citations and inferred trends as a muted tag, and builds its Sources list
  from the cited ones, so honesty here directly shapes what the PM sees.

Aim to ground the load-bearing trends: anything you'd rate `strong` should almost always have a source,
because a strong signal with no evidence is a contradiction. Watch-items and cross-domain analogies can be
inference, clearly labeled.

**Force peripheral domains.** The obvious risk is that every trend comes from the PM's own sector and its
nearest neighbors, which just mirrors back what they already know. Deliberately pull at least a couple of
trends from domains *outside* the industry that nonetheless bear on it: adjacent tech, shifts in unrelated
consumer categories, regulation from another sector that sets precedent. If outside-domain signals came
across from a Buzz Report, this is usually already met; check that at least two placed trends are
peripheral, and research more only if not. Cross-pollination is where a trends matrix earns surprise.

**Craft real trend statements.** A trend statement is a short sentence describing how something is
*significantly changing*, with a direction, not a static fact. See *Crafting trend statements* below before
writing them.

**Commit to a signal strength for each.** Rate every trend `strong`, `moderate`, or `weak` and be willing
to defend it. Strong = well-evidenced and already reshaping behavior; moderate = real but early or contested;
weak = a watch-item, plausible but thin. Resist the urge to mark everything moderate to play safe: a matrix
of hedges tells the PM nothing. A committed verdict they can argue with is worth more than a safe label they
can ignore.

### Crafting trend statements

A trend statement is one sentence with an actor, a direction of change, and enough specificity that a
competitor's matrix might not contain it. Check each draft four ways before it goes in a cell:

- **Direction.** Does it say what is moving, and which way? "X exists" or "X matters" fails.
- **Specificity.** Does it name who or what is changing, in which market or behavior, rather than a category?
- **Evidence.** Can it point to the signal behind it (`sourceUrl`), or is it honestly labeled with a `basis`?
- **Consequence.** Does the `implication` say what the shift means for this decision, not for the industry
  in general?

Common anti-patterns, and the fix for each:

- *Category labels* ("AI," "personalization," "sustainability"): name the specific shift inside the category.
- *Static facts* ("most users are on mobile"): restate as change over time, or leave it out.
- *Double trends* (two directions in one sentence): split them, since they may deserve different strengths.
- *Disguised roadmap items* ("we should add X"): trends describe the world; move the idea into an
  implication or an insight overlay.
- *Predictions without a signal* ("X will dominate by 2030"): find the signal, or rate it `weak` with
  `basis: "inference"`.

Before and after, as illustration only. These examples teach the shape; never surface them, or their
domains, to the PM.

- Before: "AI is changing customer support." After: "Support teams are routing first-contact chat to AI
  agents and keeping humans for escalations, which thins out the easy tickets that used to train new staff."
- Before: "Privacy regulation is increasing." After: "Privacy rules are converging on opt-in consent for
  sensitive data, pulling consent capture out of legal fine print and into onboarding design."
- Before: "Remote work exists." After: "Teams are normalizing async-first collaboration, shrinking the
  premium on real-time presence."

### Phase 4: Build the interactive matrix

1. The renderer ships with this skill at `scripts/render_trends_matrix.py`, relative to the folder holding
   this `SKILL.md`. Run it as is, by its full path; don't rewrite it. Use `python` if `python3` isn't
   available.
2. Assemble a `MATRIX_DATA` object matching the schema below exactly and save it as
   `<slug>-trends-matrix.json`.
3. Run it, writing the page to the outputs directory:
   ```
   python3 scripts/render_trends_matrix.py <slug>-trends-matrix.json <outputs>/<slug>-trends-matrix.html
   ```
   Read every `warning:` line it prints and fix the spec rather than ignoring it. Each one marks a trend
   whose evidence status is misstated (a strong rating with no source, a source label with no URL) or
   whose content would otherwise be altered. A cell key that matches no row and column stops the render
   with an error that lists the valid names.
4. Present the HTML and save the JSON alongside it. Presenting the file renders the page, and the PM can
   edit inline: the project, decision, and horizon fields, each trend's text and implication, signal
   ratings (click a pill to cycle it), insight titles and bodies, and adding or removing trends and
   overlays. Download JSON, Download CSV, and Copy Markdown export the edited state. When a sandbox blocks
   downloads or the clipboard, the page shows the text in a panel to copy instead. Don't rebuild that UI
   in chat; the page is the interface.

**House style.** This page is one of five toolkit pages (Buzz Report, Trends Matrix, Convergence Map, Initial Opportunity Map, Intent Statement) that share one look. The renderer's `TOOLKIT HOUSE STYLE v1` block holds the tokens, type scale, layout, shared components (kicker, title, framing cards, section headers, cards, tags, citation markers, the Sources list, the footer), theme toggle, and print rules, and it is identical in all five renderers. This page adds only its own visualization CSS after it. Don't restyle shared elements in one skill: a change to the family look goes into that block in all five at once, as the toolkit's house style guide describes. The reader's light or dark choice is stored under one key, so it carries from page to page.

**`MATRIX_DATA` schema.** Keep field names identical: the renderer validates against them, and the
Initial Opportunity Map and Intent Statement read this object as-is.

```
{
  "project":  string,
  "horizon":  string,
  "decision": string,
  "rows":    [ { "name": string, "hint": string } ],
  "columns": [ string, ... ],
  "cells":   { "<Row name> ||| <Column name>": [ trend, ... ] },
  "insights":[ insight, ... ]
}
trend  = { "id": string, "text": string, "signal": "strong"|"moderate"|"weak", "implication": string,
           "source": string, "sourceUrl": string, "basis": string }
insight= { "id": string, "title": string, "body": string, "tags": [string, ...] }
```

The cell key is the row name and column name joined by ` ||| ` (space-pipe-pipe-pipe-space). Leave a cell out
of `cells` entirely if it has no trends. Give every trend and insight a short unique `id`.

Per trend, fill **either** the source pair **or** the basis label, not a fake version of both:

- Research-grounded or carried from an upstream artifact → `source` (short label, e.g. the publication) +
  `sourceUrl` (the real link). Leave `basis` empty.
- Inference → `basis` (e.g. `"inference"`, `"PM input"`, `"analogy: retail"`). Leave `source`/`sourceUrl` empty.

### Phase 5: Synthesize into insight overlays

Seeding fills the grid; this step makes it worth reading. Step back from the cells and look for patterns that
cut across them: the same shift showing up in three rows, two forces pointing the same direction, a tension
between what Technology enables and what Policy allows. Write 2–4 **insight overlays**: each names a
cross-cutting pattern and says what it means *for the decision from Phase 1*. This is the "so what," and it's
the part a generic tool never reaches. Tag each overlay with the rows or aspects it draws from.

If Patterns or Signals in tension came across from a Buzz Report, test each against the grid: keep the ones
the cells now show, sharpen them toward the decision, and drop the ones the grid doesn't support. A tension
the report left unresolved makes a strong overlay when the matrix shows which force is pulling which way.

An overlay is synthesis, so it's inherently your interpretation, but any factual claim inside it should rest
on the sourced trends in the cells, not on new unsourced assertions smuggled in at the synthesis stage. If an
overlay leans on a specific trend, name that trend in the body so a reader can trace the reasoning back to
its citation. Keep the leap from evidence to "so what" visible; that's what lets the PM argue with it.

Offer to talk the overlays through with the PM rather than declaring them final; the PM's reaction to your
synthesis is often where the sharpest insight actually lands. Then update the file.

## Working with the PM after the first draft

The first matrix is a starting position, not an answer. Expect to iterate: the PM will cut trends that don't
ring true, correct your read of their market, and add signals only an insider would know. Fold these in and
regenerate the file. When they push back on a trend, don't just delete it; ask what's off, because the
correction is usually itself a sharper trend.

## Hand the matrix forward

- **Save the JSON.** Ask the PM to click Download JSON after any in-browser edits and save that file, plus
  the HTML, to project knowledge. The JSON is the copy downstream skills read.
- **Name the next steps, and don't start them unasked.** If no Convergence Map exists yet, it is the
  parallel sibling and can run next. The Initial Opportunity Map comes after both: it turns these insight
  overlays and strong trends into its two dimensions. The Intent Statement later reads the overlays as
  candidate points of view and the strong trends as its Problem and New Value.

## Scope

This skill builds the matrix: interview, research, seed, structure, synthesize. It does **not** run primary
research (interviews, surveys) or make the roadmap decision for the PM; it equips the decision. If the
conversation drifts toward writing the actual strategy doc or building the roadmap, that's downstream of this
artifact; deliver the matrix first, then help with the next thing as its own task.
