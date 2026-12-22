# Design Methods Toolkit for Claude

Five Claude skills that take a product question from a wide market scan to one committed direction. They are
adapted from methods in Vijay Kumar's *101 Design Methods*.

| Step | Skill | What you get | Example |
|---|---|---|---|
| 1 | **Buzz Report** (1.1) | A sourced scan of signals inside and outside your field | [page](examples/1-buzz-report.html) |
| 2 | **Trends Matrix** (1.9) | An editable grid of trends by force of change | [page](examples/2-trends-matrix.html) |
| 3 | **Convergence Map** (1.10) | A diagram of where 2 to 4 fields overlap | [page](examples/3-convergence-map.html) |
| 4 | **Initial Opportunity Map** (1.12) | A 2×2 showing where nobody plays yet | [page](examples/4-opportunity-map.html) |
| 5 | **Intent Statement** (1.14) | One committed statement of where you're heading | [page](examples/5-intent-statement.html) |

Each skill picks up what the earlier ones produced, and each also works on its own. GitHub shows the example
pages as code, so download one and open it in a browser to see it. The examples are illustrative, and their
`example.com` sources are placeholders.

## Install

### Claude app (web or desktop)

1. Open **Customize** in the left sidebar, then the **Plugins** tab.
2. Choose **Add**, then **Add marketplace**, then **Add from a repository**.
3. Enter `christophermarkbernard-lgtm/design-methods-toolkit`.
4. Install **design-methods**.

The skills run small Python scripts, so **Code execution and file creation** must be on in
**Settings > Capabilities**. On a Team or Enterprise plan, an admin may need to allow it.

### Claude Code

```text
/plugin marketplace add christophermarkbernard-lgtm/design-methods-toolkit
/plugin install design-methods@design-methods-toolkit
```

### Just one skill

Download its ZIP from the [latest release](../../releases/latest). In Claude, go to **Plugins > Add > Upload
plugin** and choose the ZIP. In some versions this is **Customize > Skills > + > Create skill > Upload a
skill**. ZIP installs don't update themselves.

## Use

Describe what you want, and Claude picks the skill:

- "Run a buzz report on scheduling software for small clinics."
- "Build a trends matrix from this buzz report."
- "Where do home fitness, insurance, and wearables overlap?"
- "Where should we play? Map our competitors on a 2×2."
- "Turn these opportunities into an intent statement."

In Claude Code you can also call one directly, for example `/design-methods:buzz-report`.

Save each step's output, such as the Markdown report or the JSON file, so the next step can read it.

## Update

In Claude Code:

```text
/plugin marketplace update design-methods-toolkit
/plugin update design-methods@design-methods-toolkit
```

## Develop

The skills need only Python 3.9 or later, with no packages to install.

```bash
python3 -m unittest discover tests   # run the checks
python3 tools/render_examples.py     # refresh the example pages
python3 tools/build_zips.py          # build the ZIPs into dist/
```

To release, set the new `version` in `.claude-plugin/plugin.json`, commit, and push a matching tag such as
`v6.0.1`. GitHub then runs the checks and publishes the ZIPs. See [docs/house-style.md](docs/house-style.md)
before changing how the pages look.

## Credit

The methods come from Vijay Kumar, *101 Design Methods* (Wiley). This is an independent adaptation and isn't
affiliated with or endorsed by the author or publisher.

## License

[MIT](LICENSE)
