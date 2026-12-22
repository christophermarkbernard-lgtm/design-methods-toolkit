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
- No license until the owner chooses one.

## Non-goals
Rewriting the methods, adding skills, or restyling the pages.

## Build plan
1. Convert the skills; check that new renderers produce the same HTML as the V6 ones.
2. Save each example's source next to its page; fill the Opportunity Map placeholders.
3. Add manifests, the ZIP builder, tests, CI, and the README.
4. Validate, build ZIPs, and install into a clean Claude Code config.
