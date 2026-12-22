# House style

All five pages share one look, defined by the `TOOLKIT HOUSE STYLE v1` block in each renderer. It holds the
colors, type scale, layout, shared components, theme toggle, and print rules.

- **To change the family look,** edit that block in one renderer, then copy it to the other four. The tests
  fail if any copy differs.
- **To change one page's visualization,** edit the `VIZ_CSS` block after it.
- **Then** run `python3 tools/render_examples.py` to refresh the example pages, and check both themes.

The block is repeated, not imported, because each skill also ships as a standalone ZIP.
