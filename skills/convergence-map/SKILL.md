---
name: convergence-map
description: >-
  Facilitates Vijay Kumar's Convergence Map method (101 Design Methods, 1.10): visualize how 2-4
  topics, industries, technologies, or fields are converging and spot innovation opportunities
  where they overlap. Produces one self-contained HTML page with an interactive flow diagram
  (topics flow through their overlaps into numbered opportunity nodes, colored by source topic,
  click to trace), grounded in the PM's domain knowledge plus live web research. Step 3 of a
  five-skill toolkit, parallel with the Trends Matrix: it seeds itself from a Buzz Report when one
  exists and runs on PM input alone when none does, and its opportunities feed the Initial
  Opportunity Map and Intent Statement. Use whenever the user asks for a "convergence map," wants
  to see where two or more markets, technologies, or trends overlap, is doing adjacent-market,
  cross-industry, or white-space opportunity work, or asks "where do X and Y overlap," "what's
  converging around [topic]," or "what's emerging at the intersection of A, B, and C."
---

# Convergence Map

## What this does

The Convergence Map (Kumar, *101 Design Methods*, method 1.10) makes visible how separate fields — industries, categories, behaviors, technologies — are starting to overlap, and uses that overlap as fertile ground for spotting innovation opportunities. The classic worked example in the book is Larry Keeley's Food Production / Wellness / Diabetes map, which surfaced ideas like nutrition-labeled portion-controlled foods sitting right at the intersection of all three.

This skill runs the PM through that method end to end: pick 2-4 topics, populate each with trends and innovations, name what's happening in the overlaps, write up the opportunities that follow, and render the whole thing as a diagram the PM can drop into a deck, doc, or Slack message.

The diagram is a left-to-right flow: topics on the left, their overlaps in the middle, numbered opportunities on the right, connected by curved flows colored by source topic. This is a deliberate departure from a literal Venn diagram — it renders the skill's own data model directly (topic → overlap → opportunity) rather than approximating it with overlapping circles, which means it scales cleanly to any number of topics or opportunities without the "4 circles isn't really a Venn diagram" caveat a true Venn layout runs into at 4 topics.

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

**This skill is step 3, parallel with the Trends Matrix (step 2).** It reads a Buzz Report and a PM brief when they exist, and can borrow from a Trends Matrix that already exists. Its `spec.json` feeds the Initial Opportunity Map, where each opportunity becomes a candidate opportunity space placed on the 2x2, and the Intent Statement, where the opportunities become candidates to commit to.

**Steps 2 and 3 are parallel.** Each depends only on the Buzz Report and each feeds the Opportunity Map, so neither waits for the other. Default to book order (1.9, then 1.10) when the PM has no preference. Either order works, because nothing reads the matrix until step 4. If the sibling already exists when one of them runs, its sourced items can be borrowed as extra seeds, but it is never a prerequisite.

**Every upstream input is optional.** With nothing upstream, run the workflow below on PM input plus your own research. The sequence gets the most out of each step; it is not a dependency. When an upstream artifact does exist, ingest it rather than re-asking or re-researching what it already answers, and carry its source URLs through unchanged so each citation still resolves to the primary source rather than to the artifact.

**Finding upstream artifacts.** Check files the PM uploaded or pasted this session, then artifacts produced earlier in this session, then project knowledge. Recognize each by its shape:

- **PM brief:** free-form Markdown or a document describing the product, who it serves, the market, and the decision. Treat its content as PM input (`source_url: null`, or basis `"PM input"`).
- **Buzz Report:** Markdown that opens `# Buzz Report` and carries `## Signals`, `## Synthesis`, and `## Sources`. Older cycles may use earlier vocabulary (crossing trends; confirmed, rejected, or inverted assumptions; transferable mechanics). Read those as the same fields: a crossing trend is a high-relevance signal or pattern, confirmed and rejected map to supported and falsified, an inverted assumption is one restated so the scan could falsify it, and a transferable mechanic is an outside-domain signal.
- **Trends Matrix:** the `MATRIX_DATA` JSON from the matrix's Download JSON button, or the HTML page itself, where the same object sits in `<script type="application/json" id="matrix-data">` (pages built from the earlier template hold it between the `/*__MATRIX_DATA__*/` and `/*__END_MATRIX_DATA__*/` markers). Prefer the downloaded JSON, since it carries the PM's in-browser edits.
- **Convergence Map:** a `spec.json` with `topics`, `overlaps`, and `opportunities`.
- **Initial Opportunity Map:** a `spec.json` with `dimensions`, `participants`, and `opportunity_spaces`.

If several versions of one artifact exist, use the newest and treat its date as the freshness line. If it's unclear whether a file is the right input, ask the PM in one line rather than guessing.

## Sourcing model: upstream artifacts, PM seeds, Claude supplements

Don't start from a blank page, and don't fabricate. Sources feed a map in this order of preference: an existing Buzz Report if one is available (see Step 0), a PM brief, the PM's own knowledge of their topics, and targeted web research to fill what those leave open. Get the upstream material and the PM's knowledge before reaching for research.

- **Carried from a Buzz Report** (when one exists). Its signals, patterns, and roadmap items are already dated and sourced, so reuse them directly instead of re-researching. Each carried item keeps its original `source_url` from the report, so a citation resolves to the primary source rather than to the report itself. If the report flagged a signal as weakly sourced, carry that caveat into the relevant opportunity's watch-out. Treat the report's date as the freshness line: newer research can update or supersede it.
- **PM input**, including anything from a PM brief, used as-is and attributed as "PM input" (`source_url: null`, because it is their expertise, not a claim needing a citation).
- **Borrowed from a Trends Matrix** (optional, only when one already exists). Its cited trends keep their `sourceUrl` as `source_url`; its `basis`-labeled trends come across as `source_url: null`.
- **Claude-researched**, from an actual web search, carrying a source URL. Never invent a trend, innovation, or statistic to fill a gap. An honestly thin topic ("PM input only, no additional sources found") is better than a fabricated one.

Aim for roughly 3 to 6 items per topic (trends and innovations combined) once the sources are combined. Fewer, well-sourced items beat a padded list.

## Workflow

### Step 0: Look for upstream work

A convergence map is the natural next move after a Buzz Report: the report scans what is moving in and around a space, and the map shows where those fields overlap and what that opens up. Before interviewing, check whether a Buzz Report is available for this space:

- the PM references, uploads, or pastes one,
- one exists in the project (if you are running inside a project that holds prior reports), or
- the PM just ran one in this session.

If one is available, read it first and use it to seed the map. Also read a PM brief if one exists: its product, segment, and named competitors suggest the anchor topic and candidate topics, and its exclusions bound the research. If neither is available, say so in one line, skip to Step 1, and run the method from scratch on PM input plus research. Upstream material is opt-in leverage, not a dependency.

**How a Buzz Report maps onto a convergence map:**

- **Scan-frame domains become candidate topics.** The report's frame lists core-adjacent and outside domains; group its signals by domain and propose each domain as a topic. Since a map wants 2 to 4 topics, propose a shortlist and let the PM confirm or refine in Step 1.
- **Signals become trends and innovations.** Each signal already carries what happened, a source URL, a domain, and a relevance verdict. A signal describing a shift is a trend; one naming a specific product, company, or launch is an innovation. File it under the matching topic, keeping its original `source_url`, and let the report's verdicts steer which signals are worth carrying (lead with the high-relevance ones).
- **Patterns and Signals in tension become overlaps.** The report's cross-domain rhymes, especially the outside-to-core ones, describe exactly what a convergence-map overlap is. Use them as overlap labels and narratives, and pull the signals they connect into the overlap's items.
- **Roadmap "Act now" items become seed opportunities.** They are already committed, reasoned bets tied to specific domains. "Watch" items and weakly-sourced flags feed the watch-outs and open questions in the opportunity deep dives.

**If a Trends Matrix already exists** (the parallel sibling, never a prerequisite), its trends can fill thin topics: file each under the topic it bears on, keeping its citation as above. Its insight overlays often describe a convergence outright, so test them as candidate overlap narratives. Don't import its rows as topics; forces of change (Technology, Policy, and so on) are lenses, not converging fields.

Two things to reconcile as you go. The report's driving question is not necessarily this map's purpose, so let the map's anchor topic (Step 1) govern which topics and overlaps you keep, not a blind copy of the report's frame. And note the report's date: if it is old, supplement its material with fresh research in Step 2.

### Step 1 — Interview the PM

If Step 0 surfaced a Buzz Report, this interview is mostly confirmation: show the candidate topics and the seed trends, innovations, and opportunities you already pulled from the report, and ask the PM what to adjust. Otherwise, ask cold (one message, can be answered together):

1. What's the anchor topic or project this convergence map is for?
2. Which 2-4 topics should the map bring together? Recommend 3 if they're unsure: it's the sweet spot for showing a real "core" overlap without the diagram getting too busy. Push back gently if they propose more than 4, or topics so distant they're unlikely to actually converge.
3. For each topic: what trends or innovations do you already know about here? (This is the seed step — don't skip straight to web research.)
4. Any scope constraints — geography, timeframe, market segment — that should bound the research?

### Step 2 — Confirm topics, then gather trends & innovations

Lock the topic list before researching. For each topic, combine the PM's seeds with targeted web research (see Sourcing model above). A "trend" is a shift in behavior, technology, business, culture, or policy; an "innovation" is a specific product, service, company, or initiative already acting on that shift. Keep each item's `text` to one crisp sentence. Also write a short (2-4 sentence) `narrative` paragraph for the topic explaining, in your own words, what's happening across those items and why it matters — the one-liners are what render as chips in the diagram; the narrative heads the topic's section in the detail write-up so that page explains something instead of just re-listing labels.

### Step 3 — Name the overlaps

For each pair of topics (and the full-N center if there are 3 or fewer topics), look across the trend/innovation lists for signals pointing at the same underlying behavior from different directions. Write a short label plus 1-3 shared items for each overlap that actually has something in it — don't force an overlap that isn't there. With 4 topics there are six possible pairs and no single center node, which gets busy fast, so keep only the overlaps that carry real signal and aim for the two or three strongest rather than filling in all six. As with topics, write a short `narrative` for each real overlap explaining what's converging and why these particular items belong together.

### Step 4 — Draft opportunity statements

This is the point of the exercise. For each meaningful overlap, speculate on what innovation could serve the emerging behavior there — a product, service, or business model that wouldn't make sense in any single topic alone but does at the intersection. Tie each opportunity explicitly to the topics it draws from. Set its `related_topics` to exactly the topics of the overlap it grows out of: the diagram routes an opportunity through an overlap only when the two topic sets match exactly, so a near-miss (an extra or missing topic) silently redraws the flow straight from the topics and usually means the overlap and the opportunity have drifted apart. For each opportunity, write three things at increasing depth:

1. `text` — one committed, specific sentence for the summary list ("a subscription meal-planning service that layers glucose-response data onto grocery delivery"), not vague hand-waving ("there could be synergy here").
2. `headline` — a short (3-6 word) name for it, useful as a heading in the deep-dive section and as the label on its diagram node.
3. `deep_dive` — 3-5 sentences expanding on the one-liner: the mechanism (how it would actually work), why it's plausible now (which trends/innovations feed it), who it's for, and a genuine watch-out or open question. This is where the real thinking goes — don't pad it with restatement of the headline.

### Step 5 — Build the spec and render

Assemble everything into the JSON structure documented under *Spec schema* below (topics and overlaps with their `narrative`, opportunities with `text`/`headline`/`deep_dive`, and a top-level `opportunities_summary` (2-3 sentences framing the set of opportunities as a whole, written last once you can see them together).

Then render the page. The renderer ships with this skill at `scripts/render_convergence_map.py`, relative to the folder holding this `SKILL.md`. Run it as is, by its full path; don't rewrite it. Use `python` if `python3` isn't available.

```
python3 scripts/render_convergence_map.py spec.json convergence-map.html
```

This produces one self-contained HTML file (inline CSS/JS/SVG, no external dependencies) that opens in any browser. Below the diagram it renders three layers of detail, in order: an opportunities summary (the intro paragraph plus the short one-line-per-opportunity grid), a deep dive into each opportunity (headline + full explanation + which topics it draws from), and a full map reference (every topic and overlap's narrative plus its complete, untruncated list of trends/innovations/shared items with citation markers), followed by an auto-generated Sources list. Save the spec JSON alongside the HTML — it's the editable source if the PM wants to tweak wording later without redoing the research.

Citations are handled automatically — you don't write a citation list. Any item that has a `source_url` gets a numbered `[N]` marker next to it (on the diagram nodes and in the map-reference rows), and the renderer collects every distinct URL into a "Sources" section at the end of the page, numbered in first-appearance order, that the markers link down to. Items sourced from the PM's own knowledge (`source_url: null`) stay unmarked, which is what visibly separates researched claims from the PM's expertise. So the only thing you have to get right is putting a real URL on every claim Claude sourced from the web — the cross-referencing takes care of itself.

**House style.** This page is one of five toolkit pages (Buzz Report, Trends Matrix, Convergence Map, Initial Opportunity Map, Intent Statement) that share one look. The renderer's `TOOLKIT HOUSE STYLE v1` block holds the tokens, type scale, layout, shared components (kicker, title, framing cards, section headers, cards, tags, citation markers, the Sources list, the footer), theme toggle, and print rules, and it is identical in all five renderers. This page adds only its own visualization CSS after it. Don't restyle shared elements in one skill: a change to the family look goes into that block in all five at once, as the toolkit's house style guide describes. The reader's light or dark choice is stored under one key, so it carries from page to page.

### Step 6 — Walk through it with the PM

Hand over the HTML file. Call out the 2-3 strongest opportunities in your own summary rather than just pointing at the file. Ask if any topic, trend, or opportunity should be added, cut, or reworded — this is meant to be iterated on, not delivered as a one-shot.

### Step 7: Hand the map forward

- **Save the spec.** Ask the PM to save `spec.json` (and the HTML) to project knowledge. The spec is the copy downstream skills read, so regenerate it whenever the wording changes.
- **Name the next steps, and don't start them unasked.** If no Trends Matrix exists yet, it is the parallel sibling and can run next. The Initial Opportunity Map comes after both: it places each opportunity here on its 2x2 and tests whether the white space is real. The Intent Statement later reads these opportunities as candidates to commit to.

## Spec schema

The renderer reads this structure. Keep topic names exactly consistent wherever they're referenced (`overlaps[].topics`, `opportunities[].related_topics`), since matching is by exact name.

```json
{
  "title": "Topic A × Topic B × Topic C Convergence Map",
  "subtitle": "Innovation opportunities at the overlaps",
  "kicker": "CONVERGENCE MAP · METHOD 1.10",
  "opportunities_summary": "2-3 sentences on the pattern across the opportunities, written last.",
  "topics": [
    {
      "name": "Topic A",
      "color": "#5B9DFF",
      "narrative": "2-4 sentences on what is happening across this topic's items and why it matters.",
      "trends": [ { "text": "One crisp sentence describing a shift.", "source_url": "https://..." } ],
      "innovations": [ { "text": "A specific product, company, or initiative acting on it.", "source_url": null } ]
    }
  ],
  "overlaps": [
    {
      "topics": ["Topic A", "Topic B"],
      "narrative": "What is converging here and why these items belong together.",
      "items": [ { "text": "A shared signal from both directions.", "source_url": "https://..." } ]
    }
  ],
  "opportunities": [
    {
      "headline": "Three to six words",
      "text": "One committed, specific sentence.",
      "deep_dive": "3-5 sentences: mechanism, why now, who it's for, a genuine watch-out.",
      "related_topics": ["Topic A", "Topic B"]
    }
  ]
}
```

Field notes:

- `topics`: 2-4 entries. `name` is required. `color` is optional; a palette is assigned by position when it's omitted. `narrative` heads the topic's section in the written detail.
- `trends`, `innovations`, `overlaps[].items`: each item is `{ "text", "source_url" }`. Use `source_url: null` for PM input. A Claude-sourced item always has a real URL; if nothing citable was found, leave the item out. Only `http(s)` URLs become citations.
- `overlaps`: `topics` names 2 topics for a pairwise overlap, or all of them for a full-center overlap (meaningful with 3 topics). Include only overlaps that carry real signal.
- `opportunities`: set `related_topics` to exactly the topics of the overlap the opportunity grows out of, so its flow routes through that overlap (see *Diagram notes*). `headline` labels the node and the deep dive; it defaults to a truncated `text`.
- Citations are automatic: never add a citation list field. The renderer numbers each distinct `source_url` in first-appearance order.
- Keep `text` to one sentence and `narrative` / `deep_dive` to a short paragraph; the renderer doesn't truncate them in the written sections.

## Diagram notes

- Three columns, left to right: topics, then their overlaps, then numbered opportunities. Curved flows connect a topic to every overlap it feeds, and an overlap to the opportunity it produces — colored by source topic so it's visible at a glance which topics contribute to which opportunity.
- This scales to any number of topics (2-4), overlaps, or opportunities without approximation — unlike a literal Venn diagram, which has to fudge the geometry once you get to 4 circles. There's no caveat to give the PM here about the diagram being a visual approximation.
- Every node — a topic, an overlap, or an opportunity — is a compact click-to-expand pill, dimming everything else and highlighting only the flows connected to it when clicked. That highlight is the main reason this layout is worth using over a Venn diagram: a PM can click an opportunity and watch exactly which topics and overlaps it traces back to, or click a topic and see everywhere it feeds forward into. Clicking empty space or pressing Escape resets it. Because it relies on JS, it's best experienced live in a browser. For a static hand-off, printing or saving to PDF falls back to a print stylesheet that shows every flow undimmed on a light background, and the full written detail below the diagram is present regardless. The page also ships with a light and a dark theme: it follows the reader's system setting by default (defaulting to the dark editorial look otherwise), with a toggle in the top-right that overrides and is remembered, and print always uses the light theme.
- For legibility, each node's expanded detail shows a highlight reel (up to 3 trends + 3 innovations per topic, 4 items per overlap). Nothing is lost: the "map in detail" section below always lists every trend, innovation, and shared item in full, each with its citation marker.
- Every sourced item carries a small `[N]` citation marker (on the diagram and in the detail sections) that links down to a de-duplicated "Sources" list at the end of the page. PM-supplied items (no `source_url`) stay unmarked, which is what visibly separates researched claims from the PM's own expertise.
- An opportunity whose `related_topics` names exactly the topics of an existing overlap gets its flow drawn from that overlap. If it names only one topic, the flow is drawn straight from that topic (skipping the overlap column). If it names topics that don't match any overlap you defined, the flow is drawn straight from each of those topics — worth noticing, since it usually means you skipped writing up a real overlap in Step 3.

## Output

One self-contained, shareable HTML file per convergence map: the interactive diagram plus the three written detail layers and an auto-generated Sources list. It carries a light and a dark theme (default follows the reader's system, with a toggle) and a print stylesheet for static hand-off. No separate Markdown or Word deliverable is produced by default. If the PM later wants a written report or slide version of the same content, that's a separate ask (Buzz Report / deck skills already cover those formats). The `spec.json` saved alongside the page is the handoff artifact for the Initial Opportunity Map and Intent Statement.
