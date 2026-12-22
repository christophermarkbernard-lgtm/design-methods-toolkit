---
name: initial-opportunity-map
description: >-
  Facilitates Vijay Kumar's Initial Opportunity Map method (101 Design Methods, 1.12) for deciding
  where an organization should play: plot industry participants on a 2×2 of two strategically
  significant dimensions, surface the empty regions where no one plays, and speculate on innovation
  moves into that white space. Produces one self-contained interactive HTML 2×2 with participant
  bubbles, dashed opportunity-space regions, optional trend arrows, and written detail. Step 4 of a
  five-skill toolkit: a Trends Matrix seeds the two dimensions, a Buzz Report the participants, and a
  Convergence Map the opportunity spaces. Each is optional, and it runs on PM input plus research
  when none exists. Its spec feeds the Intent Statement. Use whenever the user asks for an
  "opportunity map," "initial opportunity map," a "2×2" or "positioning map" of a market, asks
  "where should we play," or wants competitors mapped against two dimensions to find an opening.
---

# Initial Opportunity Map

## What this does

The Initial Opportunity Map (Kumar, *101 Design Methods*, method 1.12) answers
the fundamental early-stage strategy question: **where to play?** It plots the
participants operating in an industry on a 2×2 map whose two axes are dimensions
found to be strategically significant based on the trends reshaping that
industry. Seeing where everyone clusters makes the *empty* regions visible —
opportunity spaces where no participant currently plays — and the method then
speculates on how the organization could move into that white space.

The book's worked example is a 2007 life-insurance project: the team mapped
players on "tangible ↔ intangible offering" and "financial ↔ non-financial
value," saw that incumbents crowded the tangible/financial corner while
genealogists, personal historians, and storytellers occupied the
intangible/non-financial corner alone, and identified legacy planning — a
curated bundle of memories, lessons, and values rather than an impersonal check
— as the opportunity space to move toward.

This skill runs the PM through the method end to end — choose two dimensions,
plot the participants, name the empty spaces, speculate on the moves — and
renders it as an interactive 2×2 the PM can drop into a deck, doc, or Slack
message.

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

**This skill is step 4, where the two parallel branches rejoin.** It reads the Trends Matrix, the Buzz Report, the Convergence Map, and a PM brief, any of which may be missing. Its `spec.json` feeds the Intent Statement, where the opportunity spaces become candidate opportunities and the two dimensions scaffold the point of view.

**Steps 2 and 3 are parallel.** Each depends only on the Buzz Report and each feeds the Opportunity Map, so neither waits for the other. Default to book order (1.9, then 1.10) when the PM has no preference. Either order works, because nothing reads the matrix until step 4. If the sibling already exists when one of them runs, its sourced items can be borrowed as extra seeds, but it is never a prerequisite.

**Every upstream input is optional.** With nothing upstream, run the workflow below on PM input plus your own research. The sequence gets the most out of each step; it is not a dependency. When an upstream artifact does exist, ingest it rather than re-asking or re-researching what it already answers, and carry its source URLs through unchanged so each citation still resolves to the primary source rather than to the artifact.

**Finding upstream artifacts.** Check files the PM uploaded or pasted this session, then artifacts produced earlier in this session, then project knowledge. Recognize each by its shape:

- **PM brief:** free-form Markdown or a document describing the product, who it serves, the market, and the decision. Treat its content as PM input (`source_url: null`, or basis `"PM input"`).
- **Buzz Report:** Markdown that opens `# Buzz Report` and carries `## Signals`, `## Synthesis`, and `## Sources`. Older cycles may use earlier vocabulary (crossing trends; confirmed, rejected, or inverted assumptions; transferable mechanics). Read those as the same fields: a crossing trend is a high-relevance signal or pattern, confirmed and rejected map to supported and falsified, an inverted assumption is one restated so the scan could falsify it, and a transferable mechanic is an outside-domain signal.
- **Trends Matrix:** the `MATRIX_DATA` JSON from the matrix's Download JSON button, or the HTML page itself, where the same object sits in `<script type="application/json" id="matrix-data">` (pages built from the earlier template hold it between the `/*__MATRIX_DATA__*/` and `/*__END_MATRIX_DATA__*/` markers). Prefer the downloaded JSON, since it carries the PM's in-browser edits.
- **Convergence Map:** a `spec.json` with `topics`, `overlaps`, and `opportunities`.
- **Initial Opportunity Map:** a `spec.json` with `dimensions`, `participants`, and `opportunity_spaces`.

If several versions of one artifact exist, use the newest and treat its date as the freshness line. If it's unclear whether a file is the right input, ask the PM in one line rather than guessing.

### What each upstream artifact supplies

This is a **synthesis** method: it's strongest when it consumes the output of the discovery methods that
come before it. The general rule: **upstream skills supply the raw material (trends, participants,
opportunities); this skill supplies the two axes and the plotting judgment.** Each input below is
optional. When one is missing, fill that part the standalone way (PM input plus research) and still use
the others.

- **Trends Matrix → the two dimensions.** The book is explicit that dimensions should be *"prompted by
  these trends."* Load `MATRIX_DATA` (see *Finding upstream artifacts*). Its `insights[]` overlays are the
  best starting point, since each already names a cross-cutting tension; its `strong` trends show which
  way movement is running; its `decision` frames the "where to play" question. Look for the spectrums
  those trends push movement along and pick the two most strategically significant, relatively
  independent ones as the axes. Put a trend-grounded justification in each dimension's `narrative`, and
  name the trends it rests on so their citations can be traced back in the matrix.
- **Buzz Report → the participants.** Whoever or whatever is named in the report's signals and scan
  frame (companies, people, products, services) becomes the bubbles, carrying the signal's source URL.
  Infer each one's `category`; bubble `size` can reflect prominence. Look hard at participants from
  outside-domain signals: they are often the lone bubbles already sitting in the white space, the way
  personal historians and storytellers sat alone in the book's legacy-planning example. The report gives
  you the *who*; **placement on the two dimensions is your work.**
- **Convergence Map → the opportunity spaces.** Its `opportunities[]` (headline/text/deep_dive) map
  almost one-to-one onto opportunity spaces. The added judgment: *where does each sit on the 2×2?* Place
  it over a genuinely thin region. If a convergence opportunity lands in an already-crowded quadrant,
  that's a signal it's less of a white space than the convergence framing implied; note it in the
  `deep_dive` or drop it. Convergence opportunities carry no URL of their own, so to keep a citation, find
  the overlap whose `topics` match the opportunity's `related_topics` and set the space's `source_url` to
  the strongest primary source among that overlap's items. The innovations named under its topics are
  also candidate participants.
- **PM brief → the frame.** The focal incumbent, the competitor set, and stated exclusions (segments the
  effort deliberately doesn't target) come from here. A competitor table in a brief often already sorts
  players into archetypes, which is a head start on clusters but not a substitute for placing each one.

With none of these, run standalone: derive dimensions from the trends the PM knows plus research, gather
participants the same way, speculate the spaces directly. The workflow below is identical either way.

## Sourcing model: PM seeds, Claude supplements

Don't start from a blank page, and don't fabricate.

- Anything the PM supplies from their own knowledge (dimensions, participants,
  placements) is used as-is with `source_url: null` — it's their expertise.
  The same goes for anything taken from a PM brief.
- Anything Claude adds — a participant the PM didn't name, a placement based on
  research — must come from an actual web search and carry a real `source_url`.
  Never invent a participant, trend, or statistic to fill the map.
- Anything carried from an upstream artifact (a Buzz Report signal, a Convergence
  Map opportunity, a Trends Matrix trend) keeps that artifact's original
  `source_url`, so the citation resolves to the primary source rather than to the
  artifact, and it does not need re-researching.
- Bubble *placement* is judgment, not fact. A placement can be `source_url: null`
  even when the participant came from research, as long as the positioning is
  your reasoned call — but say so in the walkthrough so the PM can correct it.

## Workflow

### Step 1 — Interview the PM (and check for upstream inputs)

First check for upstream artifacts (a Trends Matrix, a Buzz Report, a
Convergence Map, or a PM brief) and read them, skipping the interview parts
they already answer. If only some exist, use those and ask for the rest. Then
ask what's still open (one message, answerable together):

1. What industry/market is this for, and what organization is deciding where to
   play? (There's usually a focal incumbent.)
2. What trends or shifts are reshaping this industry? (These drive the axes.)
3. Who are the participants operating in the space — companies, people, products,
   services?
4. Any scope constraints — geography, timeframe, segment?

### Step 2 — Choose the two key dimensions

The crux of the method — weak axes make everything downstream useless. From the
trends, identify the spectrums the industry is moving along and pick the **two**
most strategically significant, relatively independent ones. Each dimension is a
spectrum with two named poles (e.g. "Tangible ↔ Intangible offering"). Write a
2-4 sentence `narrative` per dimension, grounded in the trends. Avoid convenient
opposites that don't reveal where value is moving.

### Step 3 — Plot the industry participants

Give each participant an `x` and `y` on the two dimensions (0–1, origin
bottom-left — see the schema below). Combine PM seeds with research. Assign a
`category` (organization / practitioner / offering / service) and a `size`
reflecting prominence. Be honest about placement — the method depends on the
clusters being real. Make sure the focal incumbent is on the map; its position
anchors everything else.

### Step 4 — Identify the opportunity spaces

Find regions where **few or no participants play** but the trends suggest an
emerging need. Define an `opportunity_space` centered over each real empty region
with a `radius`. Don't force a space into a crowded quadrant. Assess each: is it
empty because it's an opportunity, or because nobody wants it?

### Step 5 — Speculate on the innovation moves

The point of the exercise. For each opportunity space, speculate on how the
organization could move in — an offering, service, or business model that fits
there and doesn't exist today. Write `text` (one committed sentence), `headline`
(3-6 words), and `deep_dive` (3-5 sentences: mechanism, why now, who it's for, a
genuine watch-out). Optionally add `trends[]` arrows showing movement from the
incumbent's position toward the opportunity.

### Step 6 — Build the spec and render

Assemble everything into the JSON structure documented under "Spec schema"
below. Then render the page. The renderer ships with this skill at `scripts/render_opportunity_map.py`, relative to the folder holding this `SKILL.md`. Run it as is, by its full path; don't rewrite it. Use `python` if `python3` isn't available.

```
python3 scripts/render_opportunity_map.py spec.json opportunity-map.html
```

This produces one self-contained HTML file (inline CSS/JS/SVG, no external
dependencies): the interactive 2×2 up top, then four written layers — innovation
opportunities (summary + cards), opportunity-space deep dives, the two dimensions
explained, and the full participant table with each player's quadrant — followed
by an auto-generated Sources list. Save the spec JSON alongside the HTML; it's
the editable source for later tweaks without redoing the research.

Citations are automatic (see schema) — put a real `source_url` on every
web-sourced participant and the `[N]` markers plus Sources list build
themselves. PM-supplied items (`source_url: null`) stay unmarked, which visibly
separates researched claims from the PM's expertise.

**House style.** This page is one of five toolkit pages (Buzz Report, Trends Matrix, Convergence Map, Initial Opportunity Map, Intent Statement) that share one look. The renderer's `TOOLKIT HOUSE STYLE v1` block holds the tokens, type scale, layout, shared components (kicker, title, framing cards, section headers, cards, tags, citation markers, the Sources list, the footer), theme toggle, and print rules, and it is identical in all five renderers. This page adds only its own visualization CSS after it. Don't restyle shared elements in one skill: a change to the family look goes into that block in all five at once, as the toolkit's house style guide describes. The reader's light or dark choice is stored under one key, so it carries from page to page.

### Step 7 — Walk through it with the PM

Hand over the HTML. Call out where participants cluster, where the clearest white
space is, and the 1-2 strongest opportunity moves in your own words. Flag any
placements that were your judgment rather than sourced, and ask whether any
participant, dimension, or opportunity should be moved, added, cut, or reworded.
This is meant to be iterated on.

### Step 8: Hand the map forward

- **Save the spec.** Ask the PM to save `spec.json` (and the HTML) to project
  knowledge. The spec is the copy the Intent Statement reads, so regenerate it
  whenever placements or wording change.
- **Name the next step, and don't start it unasked.** The Intent Statement is
  the end of the chain: it treats the opportunity spaces as candidates, uses the
  two dimensions to frame a point of view, and commits to one direction.

## Diagram notes

- Two axes cross at the plot center; four labeled poles run left/right
  (dimension X) and bottom/top (dimension Y). Participants are color-coded
  bubbles sized by prominence; opportunity spaces are dashed coral regions with a
  numbered badge; optional trend arrows show movement.
- Every bubble and opportunity space is click-to-focus: clicking one dims the
  rest so a PM can isolate a crowded quadrant or a space. Click empty space or
  press Escape to reset. The click-to-focus interaction needs JS, so it is best
  experienced live in a browser; printing or saving to PDF falls back to a
  light-themed print stylesheet, and the written sections below carry the full
  detail regardless.
- The page ships with a light and a dark theme: it follows the reader's system
  setting by default (defaulting to the dark editorial look otherwise), with a
  toggle top-right that overrides and is remembered, and print uses the light theme.
- Precision isn't the point — relative position is. Same corner reads as "these
  compete"; a lone bubble reads as "this is unusual." Place by meaning.
- The map shows a highlight; the written sections carry the full detail, so
  nothing researched is lost off the diagram.

## Spec schema

Coordinates use **`x`, `y` in 0.0–1.0 with origin (0,0) at bottom-left**:
`x=0` is the left pole of dimension X, `x=1` the right; `y=0` the bottom pole of
dimension Y, `y=1` the top; axes cross at `(0.5, 0.5)`. Out-of-range values are
clamped. Place by meaning, not precision.

```json
{
  "title": "Legacy Planning — Opportunity for a Life Insurance Company",
  "subtitle": "Where to play as life insurance moves from payout to legacy",
  "kicker": "INITIAL OPPORTUNITY MAP · METHOD 1.12",
  "dimensions": {
    "x": { "label": "Nature of the offering", "low": "Tangible offering", "high": "Intangible offering",
           "narrative": "2-4 sentences on why this dimension is strategic and what each pole means." },
    "y": { "label": "Type of value delivered", "low": "Financial", "high": "Non-financial",
           "narrative": "..." }
  },
  "participants": [
    { "name": "Life insurance (incumbent)", "x": 0.25, "y": 0.28, "size": "lg",
      "category": "organization", "note": "Current position: tangible, financial payout.", "source_url": null },
    { "name": "Personal historian", "x": 0.40, "y": 0.88, "size": "md",
      "category": "practitioner", "note": "Records life stories and memories.", "source_url": null },
    { "name": "Online memory archive", "x": 0.60, "y": 0.62, "size": "md",
      "category": "offering", "note": "Digital platforms for storing memories.", "source_url": "https://example.com/x" }
  ],
  "trends": [
    { "text": "toward emotional legacy", "from": [0.25, 0.28], "to": [0.62, 0.72] }
  ],
  "opportunity_spaces": [
    { "label": "Curated memory bundle", "x": 0.72, "y": 0.72, "radius": 0.20,
      "headline": "Curated legacy bundle",
      "text": "One committed sentence describing the opportunity.",
      "deep_dive": "3-5 sentences: mechanism, why now, who it's for, a real watch-out.",
      "source_url": null }
  ],
  "opportunities_summary": "2-3 sentences: where participants cluster, where the white space is, what direction the moves point."
}
```

Field notes:

- `dimensions.x` / `.y` are **required**. `label` names the dimension; `low` /
  `high` label the poles (left/right for X, bottom/top for Y); `narrative` is an
  optional 2-4 sentence explanation.
- `participants[]`: `name`, `x`, `y` required. `size` ∈ `sm`/`md`(default)/`lg`.
  `category` colors the bubble and fills the "Type" column: `organization` (blue),
  `practitioner`/`person` (green), `offering`/`product` (amber), `service`
  (purple); anything else → blue. `color` optionally overrides. `note` shows in
  the table. `source_url` → `null` for PM placements, a real URL for
  web-sourced ones.
- `trends[]`: optional movement arrows, each `from:[x,y]` / `to:[x,y]` plus
  optional `text`. **Visual guide only — not footnoted**, so put trend sourcing
  in a dimension `narrative`. Omit the array if unused.
- `opportunity_spaces[]`: `x`/`y`/`radius` place the dashed region (`radius`
  0–1, relative to half the plot's shorter side; ≈0.16–0.22 reads well).
  `label` draws on the map; `headline` (3-6 words) heads the deep dive; `text`
  is the summary-card sentence; `deep_dive` is the 3-5 sentence expansion.
  `source_url` is `null` for your own speculation, or the citation carried from a
  Convergence Map overlap (see *What each upstream artifact supplies*). When set,
  it renders as a `[N]` marker on the card and in the deep dive.
- `opportunities_summary`: optional, written last, reads across the whole map.
- **Citations are automatic** — never write a citation list. The renderer
  numbers every distinct `source_url` in first-appearance order, prints `[N]`
  markers, and lists them at the end. `null` items stay unmarked.

## Output

One self-contained, shareable HTML file per opportunity map: the interactive 2×2
plus four written detail layers and an auto-generated Sources list. It carries a
light and a dark theme (default follows the reader's system, with a toggle) and a
print stylesheet for static hand-off. No separate
Markdown or deck deliverable by default — if the PM wants a report or slide
version, that's a separate ask. The `spec.json` saved alongside the page is the
handoff artifact for the Intent Statement.
