---
name: buzz-report
description: >-
  Build a Buzz Report (Kumar, 101 Design Methods, 1.1): a deliberately wide scan of current
  developments and signals from the user's own field AND at least two domains entirely outside it,
  synthesized into a committed, fully sourced, roadmap-relevant point of view on a specific product
  or strategy question. Delivered as a Markdown report plus optional Word, HTML, and presentation
  renders. Step 1 of a five-skill toolkit: its report seeds the Trends Matrix, Convergence Map,
  Initial Opportunity Map, and Intent Statement, and it reads a PM brief when one is supplied. Use
  whenever the user wants to run or update a buzz report, scan for "what's buzzing," do an
  environmental, market, or trend scan, gather outside signals to inform product direction, or
  continue a buzz-report cycle inside a project. Reach for it even when the user doesn't say "buzz
  report" but describes wanting to know what's moving in and around their space.
---

# Buzz Report

A Buzz Report collects the latest developments — news, launches, shifts, opinions — from a
wide array of sources, then turns them into a committed point of view on what they mean for a
specific product or strategy question. The method comes from Vijay Kumar's *101 Design Methods*,
where it was a team ritual: many people scanned, the group discussed, and a shared repository
accumulated over time.

This skill adapts it for one person working with you. The three jobs the team used to split are
reassigned: **you run the wide scan** (in place of distributed sensing), **you and the user reason
together** (in place of group discussion), and **the project holds the history** (in place of the
shared repository). The adaptation only works if all three are honored — a scan with no synthesis
is a link dump, and synthesis with no memory is a cold snapshot every time.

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

**This skill is step 1, the head of the chain.** Nothing upstream is required. A PM brief and the project's own prior Buzz Reports are its only inputs, and both are optional. Its Markdown report is the artifact every later step parses, which is why the template below is fixed.

**Steps 2 and 3 are parallel.** Each depends only on the Buzz Report and each feeds the Opportunity Map, so neither waits for the other. Default to book order (1.9, then 1.10) when the PM has no preference. Either order works, because nothing reads the matrix until step 4. If the sibling already exists when one of them runs, its sourced items can be borrowed as extra seeds, but it is never a prerequisite.

**Every upstream input is optional.** With nothing upstream, run the workflow below on PM input plus your own research. The sequence gets the most out of each step; it is not a dependency. When an upstream artifact does exist, ingest it rather than re-asking or re-researching what it already answers, and carry its source URLs through unchanged so each citation still resolves to the primary source rather than to the artifact.

**Finding upstream artifacts.** Check files the PM uploaded or pasted this session, then artifacts produced earlier in this session, then project knowledge. Recognize each by its shape:

- **PM brief:** free-form Markdown or a document describing the product, who it serves, the market, and the decision. Treat its content as PM input (`source_url: null`, or basis `"PM input"`).
- **Buzz Report:** Markdown that opens `# Buzz Report` and carries `## Signals`, `## Synthesis`, and `## Sources`. Older cycles may use earlier vocabulary (crossing trends; confirmed, rejected, or inverted assumptions; transferable mechanics). Read those as the same fields: a crossing trend is a high-relevance signal or pattern, confirmed and rejected map to supported and falsified, an inverted assumption is one restated so the scan could falsify it, and a transferable mechanic is an outside-domain signal.
- **Trends Matrix:** the `MATRIX_DATA` JSON from the matrix's Download JSON button, or the HTML page itself, where the same object sits in `<script type="application/json" id="matrix-data">` (pages built from the earlier template hold it between the `/*__MATRIX_DATA__*/` and `/*__END_MATRIX_DATA__*/` markers). Prefer the downloaded JSON, since it carries the PM's in-browser edits.
- **Convergence Map:** a `spec.json` with `topics`, `overlaps`, and `opportunities`.
- **Initial Opportunity Map:** a `spec.json` with `dimensions`, `participants`, and `opportunity_spaces`.

If several versions of one artifact exist, use the newest and treat its date as the freshness line. If it's unclear whether a file is the right input, ask the PM in one line rather than guessing.

## Source every claim

A Buzz Report is only as good as its provenance. A signal the user can't verify is a rumor, and a
report full of unverifiable claims is worse than no report — it launders guesses as findings. So:

- **Every factual assertion traces to a specific, retrievable resource.** During the scan, capture
  each source's title, publisher, date, **and its URL** — all four — and carry them into the report.
- **No source, no claim.** If you can't point to where a fact came from, drop it. The one exception
  is your own reading of the evidence: analysis is allowed and wanted, but label it as your inference
  so the user can tell a reported fact from your interpretation of it.
- **Analytical claims rest on sourced signals.** Patterns, verdicts, and roadmap implications don't
  each carry an external link, but they must be built on the sourced signals above them and say which
  ones — never on unstated background.
- **Weight sources by reliability, not just presence.** Traceability is not credibility. Rank toward
  primary and original sources (company announcements and filings, official product or newsroom posts,
  peer-reviewed work, government and regulatory documents, named-author reporting from established
  outlets) and away from SEO or content-marketing blogs, vendor listicles, and undated aggregators. A
  claim can be fully sourced and still be wrong. For any load-bearing claim, meaning one a roadmap
  implication rests on, require a primary source or a second independent source. If it survives only in
  a weak source, keep it but mark it **(weakly sourced)** so its verdict is read with that discount.
- **Close the report with a consolidated Sources section** so the whole thing is auditable from one
  place, and the presentation can cite the same list.

## Bring no assumptions about who is running this

This skill was written in one context and will be run by people in dozens of others. Carry none of
the author's world into the session.

- Do not presume the user's industry, employer, competitors, tool stack, the sources they follow, or
  their vocabulary. Ask; don't assume.
- **Every concrete example in this file is illustration for you, never content to surface to the
  user.** Any domain, company, or tool named anywhere in these instructions is a teaching example —
  it must not appear in the report, the intake questions, or your framing unless the *user's* own
  input put it there.
- Speak in the user's terms. Mirror the language they use for their product and market; don't import
  framings they didn't offer.
- "Fresh" refers to the *author's* context, not the *user's*. A continuing cycle should absolutely
  build on the user's own prior reports (see persistence below) — that is their history, not imported
  baggage. The rule is only: nothing about who built the skill leaks into whose problem it's solving.

## The three failure modes this skill exists to beat

A capable model doing this naively fails in three specific ways. Design every phase against them.

1. **Flattening into a generic trend list.** "AI is growing," "personalization matters." True,
   useless, and writable without the scan. The antidote is specificity: every signal is a concrete,
   dated, sourced development, not a theme. A signal names *what happened*; a trend names a *category*.
   Collect the former.
2. **Over-weighting the obvious adjacent sources.** Left alone, the scan drifts to the sources
   closest to the user's own field — the ones they'd have seen anyway — and surfaces nothing new. The
   peripheral-domain forcing in Phase 2 is the structural fix; treat it as non-negotiable.
3. **Losing the discussion layer.** The value in the original method was people arguing about what the
   buzz *meant*. Don't skip from scan to document. Phase 5 is you playing that role.

## How a Buzz Report lives in a project

A skill is stateless; a project is not. Don't try to make the skill "remember" — let the project be
the memory and build the workflow to read and write it well.

- **On start, read backward.** Check the project for prior Buzz Reports and read the most recent one
  before anything else. A run is a continuation, not a fresh snapshot.
- **Write to be re-ingested.** The report's dates, tags, and structure exist so the *next run* can
  parse them. Follow the template exactly so cycles stay comparable.
- **Prompt the user to persist.** You cannot write to project knowledge or memory yourself. At the
  end, tell the user to save the deliverables into project knowledge, and suggest the specific
  meta-learnings worth putting in project memory (see Phase 6).

---

## Workflow

Move through the phases in order. Don't batch them into one wall of questions — this is a working
session, and early answers shape later phases.

### Choose the run's depth first

Before Phase 1, settle how deep this run goes. Two shapes, and the user picks (default to Standard if
they don't care):

- **Express.** A fast read: roughly 6 to 10 signals, a lighter scan, and the Markdown report only. Use
  it for a quick pulse check, a mid-cycle top-up, or when the user just wants to know what is moving.
- **Standard.** The full method: roughly 12 to 20 signals and all requested deliverables. Use it for a
  real cycle that will inform a roadmap decision.

Depth sets the scan budget in Phase 4 and the deliverable set in Phase 6. It does not relax the method:
the two-outside-domain floor, the sourcing rules, and the assumption ledger hold at both depths.

### Phase 1 — Intake

First, look for prior Buzz Reports in the project and for a PM brief (see *Finding upstream
artifacts* above).

- **If a prior report exists:** read the most recent. Intake is now short — confirm the product and
  question are unchanged, and ask what's shifted since last cycle. Don't re-interrogate context the
  project already holds.
- **If a PM brief exists:** read it before asking anything. A brief that names the product, the core
  domain, a decision, and a horizon already covers most of full intake. Extract those in the brief's
  own words, play them back in a short summary, and ask only for what is missing or too loose to scan
  against: a one-word sector still needs narrowing, and a scope question still needs to be one a
  roadmap decision could hinge on. Competitors, channels, segments, and vocabulary the brief names are
  the user's own input, so they are fair to use; that isn't the author-context leakage the rule above
  forbids. Exclusions the brief states (segments it explicitly doesn't target) bound the scan frame in
  Phase 2. If a prior report and a brief both exist, the report carries continuity and the brief says
  what changed.
- **If neither exists:** run full intake. Establish, in the user's own words:
  - The product, offering, or strategy area in scope.
  - The **core domain(s)** — stated precisely, because everything downstream keys off what counts as
    "outside" it. A one-word sector is too vague to be useful; push for the specific slice.
  - The **specific question** this report should inform. A Buzz Report aimed at "general awareness"
    produces mush. Push for something a roadmap decision could hinge on.
  - Rough time horizon of the question, and any current roadmap context worth knowing.

### Phase 2 — Frame the scan (peripheral domain forcing)

Propose a slate of scan domains and get the user to confirm it. Two parts:

- **Core-adjacent domains** — where the directly relevant buzz lives.
- **At least two domains entirely outside the user's sector** — each with a one-line rationale for
  *why a signal there might transfer*: a reasoned bet on where a mechanism, behavior, or pressure from
  another field could rhyme with the user's. Not random.

Rules:

- **The floor is two fully-outside domains. Do not go below it**, even if the user wants to. If they
  push back, that's usually the anchoring bias the method is built to break — hold the line and explain
  why.
- **If prior cycles exist**, weight the slate using what the project remembers: lean toward outside
  domains that previously yielded signal, retire ones that produced noise.
- Let the user swap or add domains, then lock the frame before scanning.

### Phase 3 — Assumption sharpening

Before scanning, surface what the user already believes is moving — then sharpen it, so the scan
*tests* their assumptions rather than flatters them.

- Ask what they expect the scan to find.
- Apply a quality gate. Flag assumptions that are vague, self-serving, or unfalsifiable, and push each
  toward something specific enough that the scan could prove it wrong. A good assumption sounds like a
  bet the user could lose.
- Record the sharpened assumptions. Phase 5 reports which ones survived contact with the evidence.

### Phase 4 — The scan

Run web search widely across the locked domains, core and peripheral. Specificity and provenance are
won or lost here.

- **Work to a budget, then stop.** Size the scan to the run's depth: Express targets ~6 to 10
  signals, Standard ~12 to 20. Stop when new searches stop moving the picture, meaning fresh results
  keep restating signals you already have and no longer change any verdict. More signals is not a
  better report; a tight scan that answers the driving question beats a long one that buries it. If you
  blow past the budget and the question still is not covered, that usually means the frame in Phase 2
  was wrong, not that you need more links.
- **Capture signals, not themes.** Each item is a concrete development: what happened, who or what,
  when — with the source's title, publisher, date, and URL recorded for every one. A signal you can't
  attach a retrievable source to does not go in the report (see *Source every claim*).
- **Hit the peripheral share without padding.** Aim for at least a third of the signals to come from
  the fully-outside domains. If the scan is drifting almost entirely to core-adjacent sources, that is
  failure mode #2: search the outside domains harder before proceeding. But the target is a floor on
  *effort*, not a quota to stuff. A weak outside signal forced in to hit a number is worse than an
  honest note that a domain paid off thin this cycle (record that in "domains to keep / drop" so the
  next cycle can retire it). Never lower a signal's relevance verdict to make it fit, and never inflate
  one to justify its inclusion.
- **Commit to a verdict per signal — no hedging.** State a committed relevance call to the user's
  question and the reasoning behind it, and be willing to be wrong.
  - Hedge (reject): *"This might have implications worth considering."*
  - Verdict (use): *"This resets the baseline expectation for X; shipping at our current level next
    quarter would read as behind. High relevance."*
- Prefer recent, original sources over aggregators. Date everything.

### Phase 5 — Synthesis (the discussion layer, rebuilt)

This replaces group discussion. Don't jump from signals to a document — reason across them first, as
the user's sparring partner.

- **Connect to the question.** Tie signals back to the specific decision the report informs. Drop what
  doesn't bear on it.
- **Find the nonobvious patterns.** The highest-value move is where a peripheral signal rhymes with a
  core one — the connection the user's own reading would never have produced. Name those explicitly.
- **Surface the tensions, not just the rhymes.** Where signals contradict each other, or a source's
  framing cuts against the consensus, say so instead of smoothing it over. Two sources disagreeing on
  what happened, a stated direction that a later signal walks back, evidence that points the opposite
  way from the obvious read: these are often more decision-relevant than the agreements. Name the
  tension, say which signal you weight more and why, and leave genuinely unresolved ones flagged
  rather than resolved by force.
- **Run the assumption ledger.** Report which Phase 3 assumptions the evidence supported, which it
  falsified, which it left open. Falsified assumptions are often the most valuable output.
- **Commit to roadmap implications.** A committed read, not a menu. Distinguish "act on this now" from
  "watch this."
- **If prior cycles exist**, add the longitudinal layer: what's durable versus flash, which themes
  recur, which assumptions keep getting falsified cycle over cycle.

### Phase 6 — Output and persistence

Confirm the deliverable set before building anything. The Markdown report is always produced. Beyond
it there are three optional renders, so ask which the user actually needs rather than assuming all of
them: a Word document, a self-contained HTML report, and a presentation. Express runs are Markdown
only by default. The HTML report is a light, single-file web version, good for sharing a link or
reading in a browser, and cheaper than the deck. The presentation is the most expensive artifact to
build and QA, so treat it as opt-in for a given run: build it when the report is going to be
presented, and skip it when the report is going into project knowledge to feed a downstream method.

1. **The report in Markdown** (`.md`), using the template below. Always produced. This is the
   canonical copy: it is what the next cycle reads back in, so keep it exactly to template.
2. **The same report as a formatted Word document** (`.docx`), when requested. Same content, built
   for a person to read and share. Read `references/word-report-style.md` for the document styling
   before building it. The Markdown and Word versions must not drift: the `.docx` is a formatted
   rendering of the `.md`, not a second draft.
3. **A presentation** (`.pptx`), when requested, built from that report. Read
   `references/presentation-style.md` for the visual system and the report→slide mapping before
   building it. Lead with data visualization: anything in the report that is countable or comparable
   (the spread of relevance verdicts, the core-vs-outside domain mix, assumption-ledger outcomes, the
   act-vs-watch split, the timeline of signals) becomes a chart, not a bullet list.
4. **A self-contained HTML report** (`.html`), when requested. The renderer ships with this
   skill at `scripts/render_buzz_report.py`, relative to the folder holding this `SKILL.md`. Run it as
   is, by its full path, on the saved Markdown; don't rewrite it. Use `python` if `python3` isn't available:
   ```
   python3 scripts/render_buzz_report.py <report>.md <outputs>/<report>.html
   ```
   It reads the `.md` itself, so the HTML can't drift from it. The page opens with a scan profile
   (domain mix, relevance, assumption outcomes, and the act-versus-watch split as bars), then the
   signal cards with outside-domain signals on a violet edge, the synthesis, and a Sources list every
   signal links to. Fix any `warning:` line it prints in the Markdown, then re-render.

**House style.** This page is one of five toolkit pages (Buzz Report, Trends Matrix, Convergence Map, Initial Opportunity Map, Intent Statement) that share one look. The renderer's `TOOLKIT HOUSE STYLE v1` block holds the tokens, type scale, layout, shared components (kicker, title, framing cards, section headers, cards, tags, citation markers, the Sources list, the footer), theme toggle, and print rules, and it is identical in all five renderers. This page adds only its own visualization CSS after it. Don't restyle shared elements in one skill: a change to the family look goes into that block in all five at once, as the toolkit's house style guide describes. The reader's light or dark choice is stored under one key, so it carries from page to page.

Then close the loop on memory:

- Tell the user to **save the deliverables into project knowledge** so the next cycle can read them.
  The Markdown report is the copy the next cycle parses, so make sure that one is saved even if they
  only keep the Word file for themselves.
- Suggest **meta-learnings for project memory** — the compounding layer:
  - Durable context that shouldn't need re-asking (product, core domain, standing question).
  - Which outside domains yielded real signal versus noise (feeds Phase 2 next time).
  - Recurring assumption biases the user tends to hold (sharpens Phase 3 next time).

Then hand the report forward:

- **Name the next methods, and don't start them unasked.** The Trends Matrix (1.9) and the Convergence
  Map (1.10) both build directly on this report and can run in either order. Each parses the Markdown
  copy, so that's the one to keep in project knowledge.
- **Keep the parse points intact.** Downstream skills read the template's fields by name (see *What
  downstream skills read* below the template), so a renamed heading or label silently drops content
  from the next step.

---

## Report template

Use this structure exactly. The consistency is what lets the next cycle parse and compare reports,
and what the presentation builds from.

```markdown
# Buzz Report — [Product / area] — [YYYY-MM-DD] (Cycle [N])

**Driving question:** [the specific question this report informs]
**Scan frame:** [core-adjacent domains] + [outside domains, marked]

## Signals

### [Signal headline — concrete and specific]

- **What:** [what happened, who/what, when]
- **Source:** [Title], [Publisher], [date] — [URL]  *(append "(weakly sourced)" if it rests on a single weak source)*
- **Domain:** [core-adjacent | OUTSIDE: domain name]
- **Verdict:** [committed relevance call + reasoning, no hedging]

[repeat per signal; keep outside-domain signals clearly marked]

## Synthesis

**Patterns:** [cross-domain connections, especially outside↔core rhymes]

**Signals in tension:** [contradictions between signals or against consensus; which you weight more
and why; genuinely unresolved ones left flagged. Omit only if the scan surfaced none.]

**Assumption ledger:**
- [Assumption] → [supported / falsified / open] — [why]

**Roadmap implications:**
- Act now: [committed reads]
- Watch: [things to track, not yet act on]

## For next cycle

- Watch list: [specific developments to track]
- Domains to keep / drop: [which outside domains paid off this cycle]

## Sources

1. [Title] — [Publisher], [date] — [URL]
2. ...
[every signal's source, numbered, resolvable from this one list]
```

### What downstream skills read

- **Trends Matrix:** each signal's What, Source, Domain, and Verdict become a sourced trend statement;
  the driving question becomes its `decision`; the assumption ledger seeds its assumption step; Patterns
  and Signals in tension seed its insight overlays.
- **Convergence Map:** scan-frame domains become candidate topics; signals become trends and
  innovations; Patterns and Signals in tension become overlaps; Act now items become seed opportunities;
  Watch items and weakly-sourced flags become watch-outs.
- **Initial Opportunity Map:** the companies, products, services, and practitioners named in signals
  become participants on the 2x2, each carrying its signal's URL.
- **Intent Statement:** Act now items become candidate opportunities; falsified assumptions feed the
  Failures rationale; Signals in tension and Watch items feed Risk.

## Scope boundaries

This skill builds a Buzz Report (report in Markdown, plus optional Word, HTML, and presentation
renders) and stops there. It does not run interviews, build the trends matrix or convergence map, or
make the roadmap decision itself. It produces the committed, sourced environmental read those
downstream skills consume (see *Where this sits in the toolkit*). If the user wants ongoing distributed
sensing across a team, note that this is the solo adaptation; the team version is the original method
in Kumar.
