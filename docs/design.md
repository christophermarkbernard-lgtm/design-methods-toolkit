# Design: installable 101 Design Methods toolkit

**Status:** approved 2026-12-21

## Intent
Let anyone, including non-technical PMs, install the five-skill toolkit in Claude from a public GitHub
repo, and get updates from it.

## Approaches considered
1. **Plugin repo plus per-skill ZIPs (chosen).** One install adds all five skills in Claude Code or the
   Claude app. ZIPs cover people who want one skill.
2. **ZIPs only.** Simpler, but five uploads and no updates.
3. **Shell install script.** Only reaches Claude Code users, and asks them to run a remote script.

## Decisions
- The repo root is both the marketplace (`design-methods-toolkit`) and its one plugin (`design-methods`).
- Renderers live in `skills/<name>/scripts/` instead of inside `SKILL.md`, so Claude runs them rather than
  loading and retyping them. Script and instructions now update together, so copies can't go stale.
- Each skill folder is self-contained, because each also ships as its own ZIP. The shared house style block
  is therefore repeated in all five renderers, and a test fails if the copies differ.
- Buzz Report's Word and presentation references are built from the fallback rules in the V6 skill.
- Method text is otherwise unchanged from V6.
- MIT license, included in every ZIP.

## Preview site (approved 2026-12-22)
- A public GitHub Pages site shows each skill's purpose, a prompt to try, and a live preview of its example.
- `tools/build_site.py` builds it from the renderers' house style and the example sources, so it can't drift.
- `/design-methods:guide` gives installed users the link. Rejected: opening the page whenever Claude starts,
  because it would interrupt sessions that have nothing to do with these skills.
- The five examples follow one fictional scheduling company, using real sources checked in December 2026. Each
  step reuses the earlier steps' findings and citations. Recheck the sources when refreshing them.

## Non-goals
Rewriting the methods, adding skills, or restyling the pages.

## Build plan
1. Convert the skills; check that new renderers produce the same HTML as the V6 ones.
2. Save each example's source next to its page; fill the Opportunity Map placeholders.
3. Add manifests, the ZIP builder, tests, CI, and the README.
4. Validate, build ZIPs, and install into a clean Claude Code config.
