#!/usr/bin/env python3
"""Build the preview website. Usage: python3 tools/build_site.py [output_dir]

Writes index.html plus freshly rendered example pages (default: _site/). Colors, type,
and components come from the renderers' shared house style, so the site matches the
pages the skills produce. Previews are live copies of the example pages.
"""
import html
import importlib.util
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import render_examples  # noqa: E402

REPO = "christophermarkbernard-lgtm/design-methods-toolkit"
REPO_URL = f"https://github.com/{REPO}"
SITE_URL = "https://christophermarkbernard-lgtm.github.io/design-methods-toolkit/"
DESCRIPTION = ("Five Claude skills that take a product question from a wide market scan to one committed "
               "direction. See what each one makes and how to use it.")

# In chain order. "focus" is the part of the example page the preview scrolls to.
SKILLS = [
    {"id": "buzz-report", "name": "Buzz Report", "method": "1.1", "page": "1-buzz-report.html", "focus": ".kicker",
     "tagline": "Find out what's moving, in your field and outside it",
     "what": "Claude scans your own field and at least two unrelated ones, then commits to a point of view on "
             "what the signals mean for your question. Every signal links to its source.",
     "when": "You're starting something new, or your view of the market feels out of date.",
     "prompt": "Run a buzz report on scheduling software for small clinics.",
     "story": "Only 27% of cancelled visits are rebooked within 30 days, and an airline has a better idea.",
     "makes": "A Markdown report, plus a web page, Word document, or slides if you want them",
     "next": "Signals, patterns, and tensions for every later step"},
    {"id": "trends-matrix", "name": "Trends Matrix", "method": "1.9", "page": "2-trends-matrix.html", "focus": ".kicker",
     "tagline": "Sort the forces changing your market",
     "what": "Claude interviews you about your product and the decision you face, then fills a grid with "
             "researched trends. You confirm, edit, or cut each one, and Claude helps you find the patterns.",
     "when": "You have plenty of signals and need to see which ones matter to a decision.",
     "prompt": "Build a trends matrix from this buzz report.",
     "story": "The biggest leak comes after a cancellation, where reminders can't help.",
     "makes": "A web page you can edit in your browser, plus its data file",
     "next": "The trends that suggest the two axes of your Opportunity Map"},
    {"id": "convergence-map", "name": "Convergence Map", "method": "1.10", "page": "3-convergence-map.html", "focus": "#diagram-wrap",
     "tagline": "See where separate fields overlap",
     "what": "Pick two to four topics. Claude researches each one, names what's happening where they meet, and "
             "writes up the opportunities that follow.",
     "when": "You suspect the opening is between categories rather than inside one.",
     "prompt": "Where do clinic scheduling, AI phone agents, and standby lists overlap?",
     "story": "Scheduling, AI phone agents, and standby lists all meet when a patient cancels.",
     "makes": "An interactive diagram: click any topic, overlap, or opportunity to trace it",
     "next": "Candidate opportunities to place on the Opportunity Map"},
    {"id": "initial-opportunity-map", "name": "Initial Opportunity Map", "method": "1.12", "page": "4-opportunity-map.html", "focus": "#map-wrap",
     "tagline": "Find the space nobody occupies",
     "what": "Claude helps you choose two dimensions that matter, plots who already plays where, and marks the "
             "empty regions you could move into.",
     "when": "You need to decide where to play, or show a team why a space is open.",
     "prompt": "Where should we play? Map our competitors on a 2×2.",
     "story": "Phone tools crowd one side. Recovering a lost visit for the patient is nearly empty.",
     "makes": "An interactive 2×2 with written detail for each opening",
     "next": "Opportunity spaces to choose between"},
    {"id": "intent-statement", "name": "Intent Statement", "method": "1.14", "page": "5-intent-statement.html", "focus": ".kicker",
     "tagline": "Commit to one direction",
     "what": "Claude reviews the opportunities with you, helps you take a point of view, and writes one clear "
             "statement of where you're heading, with the reasoning and risks behind it.",
     "when": "You have good options and need a team to agree on one.",
     "prompt": "Turn these opportunities into an intent statement.",
     "story": "Make every cancelled visit the start of the next one.",
     "makes": "A one-page statement you can share with your team",
     "next": ""},
]

QUESTIONS = [
    ("Do I have to use all five?", "No. Each skill works on its own. Used in order, each one picks up what the "
     "earlier ones produced, so you answer fewer questions and the sources carry through."),
    ("Which should I start with?", "Start with a Buzz Report if the question is still open. If you already know "
     "your market and need to choose where to play, go straight to the Initial Opportunity Map."),
    ("How do I pass one step's work to the next?", "Keep the files Claude gives you, such as the Markdown report or "
     "the JSON file. Continue in the same conversation, or attach them to a new one."),
    ("Can I trust the research?", "Check it before you rely on it. Claude links its sources so you can open them, "
     "and it can still misread one."),
    ("Are these examples real?", "The research is real and links to its sources, checked in December 2026. The company and its "
     "plans are fictional, and the map positions and recommendations are illustrations, not advice."),
]

SITE_CSS = """
/* Preview site: hero, chain, skill sections, install */
html{scroll-behavior:smooth}
.site{max-width:1120px;margin:0 auto}
.site h1{font-size:clamp(30px,5vw,46px);max-width:760px;text-wrap:balance}
.site .subtitle{font-size:17px;max-width:620px;margin-bottom:26px}
.actions{display:flex;justify-content:center;flex-wrap:wrap;gap:10px;margin:0 0 44px}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 20px;border-radius:999px;border:1px solid var(--border-2);background:var(--card-bg);color:var(--ink);font-size:14.5px;font-weight:700;text-decoration:none;cursor:pointer}
.btn:hover{border-color:var(--accent)}
.btn.primary{background:var(--accent);border-color:var(--accent);color:var(--on-accent)}
.chain{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,1fr);grid-template-rows:auto auto;gap:14px 40px;align-items:center}
.chain li{position:relative}
.chain li:nth-child(1){grid-area:1/1/3/2} .chain li:nth-child(2){grid-area:1/2} .chain li:nth-child(3){grid-area:2/2}
.chain li:nth-child(4){grid-area:1/3/3/4} .chain li:nth-child(5){grid-area:1/4/3/5}
.chain li:not(:first-child)::before{content:'\\2192';position:absolute;left:-29px;top:50%;transform:translateY(-50%);color:var(--muted);font-size:18px}
.chain a{display:block;background:var(--card-bg);border:1px solid var(--border);border-top:3px solid var(--hue);border-radius:14px;padding:14px 16px;text-decoration:none;color:var(--ink)}
.chain a:hover{border-color:var(--hue)}
.chain b{display:block;font-size:15px;font-weight:800;margin-bottom:4px}
.chain span{display:block;font-size:13px;line-height:1.45;color:var(--muted)}
.chain-note{text-align:center;color:var(--muted);font-size:13.5px;line-height:1.5;margin:18px auto 0;max-width:620px}
.skill{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:44px;align-items:center;margin-top:88px;scroll-margin-top:32px}
.skill-head{display:flex;align-items:center;gap:12px;margin-bottom:12px}
.step{flex:0 0 auto;width:34px;height:34px;border-radius:10px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:15px;border:1px solid var(--hue)}
.skill h2{margin:0;font-size:24px;font-weight:900;letter-spacing:-0.01em}
.skill .tagline{font-size:16.5px;font-weight:700;line-height:1.4;margin:0 0 10px;color:var(--ink)}
.skill .prose{margin-bottom:16px}
.facts{margin:16px 0 0;display:grid;grid-template-columns:auto 1fr;gap:9px 14px;font-size:13.5px;line-height:1.5}
.facts dt{font-weight:700;color:var(--muted)} .facts dd{margin:0;color:var(--body-text)}
.say{display:flex;align-items:center;gap:12px;background:var(--accent-soft-bg);border:1px solid var(--accent-soft-border);border-radius:12px;padding:10px 10px 10px 16px}
.say p{margin:0;flex:1;font-size:14.5px;line-height:1.45;color:var(--ink)}
.say small{display:block;font-size:12px;font-weight:700;color:var(--accent-text);margin-bottom:2px}
.copy{flex:0 0 auto;min-width:68px;min-height:40px;border-radius:9px;border:1px solid var(--border-2);background:var(--surface);color:var(--ink);font-size:13px;font-weight:700;cursor:pointer}
.copy:hover{border-color:var(--accent)}
.shot{position:relative;aspect-ratio:4/3;overflow:hidden;border:1px solid var(--border-2);border-radius:14px;background:var(--page-bg);box-shadow:0 14px 40px var(--shadow)}
.shot iframe{position:absolute;top:0;left:0;width:1160px;height:870px;border:0;transform-origin:0 0;transform:scale(.55);pointer-events:none}
.shot a{position:absolute;inset:0;border-radius:14px}
.shot a:hover{box-shadow:inset 0 0 0 2px var(--accent)} .shot a:focus-visible{outline-offset:-3px}
.open{display:inline-flex;align-items:center;min-height:44px;color:var(--accent-text);font-size:14px;font-weight:700;text-decoration:none}
.links{display:flex;flex-wrap:wrap;align-items:center;gap:0 14px;margin-top:4px}
.story{font-size:14.5px;line-height:1.5;color:var(--body-text);margin:14px 0 0}
.open:hover{text-decoration:underline}
.site .section{max-width:none;margin-top:96px;scroll-margin-top:32px}
.install{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.install .card{padding:22px}
.install ol{margin:0;padding-left:20px} .install li,.install p{font-size:14px;line-height:1.6;color:var(--body-text)} .install li{margin-bottom:6px} .install p{margin:0 0 12px}
.install a,.plain a{color:var(--link)}
.cmd{display:flex;align-items:center;gap:8px;margin-top:10px;background:var(--field-bg);border-radius:10px;padding:8px 8px 8px 12px}
.cmd code{flex:1;min-width:0;font-size:12.5px;line-height:1.5;overflow-wrap:anywhere;color:var(--ink)}
.zips{list-style:none;padding:0 !important;margin:0}
.zips li{margin:0;border-bottom:1px solid var(--border-soft)} .zips a{display:flex;align-items:center;min-height:40px}
.qa{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:26px 44px;margin:0}
.qa dt{font-size:15px;font-weight:800;margin-bottom:5px} .qa dd{margin:0;font-size:14.5px;line-height:1.6;color:var(--body-text)}
.site .note{max-width:none;margin-top:80px;font-size:13px} .note a{color:var(--link)}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
@media (max-width:900px){
body{padding-top:72px} #theme-btn{position:absolute}
.chain{display:flex;flex-direction:column;align-items:stretch;gap:10px} .chain li::before{display:none}
.skill{grid-template-columns:minmax(0,1fr);gap:24px;margin-top:68px} .install,.qa{grid-template-columns:minmax(0,1fr)}
}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
@media print{.shot,.copy,.actions{display:none}}
"""

SITE_JS = """<script>
(function () {
  var root = document.documentElement, status = document.getElementById('status');
  document.querySelectorAll('.copy').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var text = btn.getAttribute('data-copy');
      function done(label) {
        btn.textContent = label; status.textContent = label;
        setTimeout(function () { btn.textContent = 'Copy'; status.textContent = ''; }, 1800);
      }
      if (!navigator.clipboard) { done('Select it'); return; }
      navigator.clipboard.writeText(text).then(function () { done('Copied'); }, function () { done('Select it'); });
    });
  });
  // Previews: scale each live example to its frame, show the useful part, follow the theme.
  // Opened straight from disk, browsers block access into frames, so previews just show the top.
  document.querySelectorAll('.shot').forEach(function (shot) {
    var frame = shot.querySelector('iframe');
    function fit() {
      var w = shot.clientWidth, inner = w < 480 ? 820 : 1160;
      frame.style.width = inner + 'px';
      frame.style.height = Math.ceil(inner * shot.clientHeight / w) + 'px';
      frame.style.transform = 'scale(' + w / inner + ')';
      show();
    }
    function show() {
      try {
        var doc = frame.contentDocument, target = doc.querySelector(frame.getAttribute('data-focus'));
        var theme = root.getAttribute('data-theme');
        if (theme) doc.documentElement.setAttribute('data-theme', theme);
        var btn = doc.getElementById('theme-btn'); if (btn) btn.style.display = 'none';
        doc.documentElement.style.overflow = 'hidden';
        if (target) frame.contentWindow.scrollTo(0, target.getBoundingClientRect().top + frame.contentWindow.scrollY - 28);
      } catch (e) {}
    }
    frame.addEventListener('load', show);
    new ResizeObserver(fit).observe(shot);
    new MutationObserver(show).observe(root, {attributes: true, attributeFilter: ['data-theme']});
  });
})();
</script>"""


def load_house():
    """The house style lives in every renderer and tests keep the copies identical, so any one will do."""
    path = ROOT / "skills/intent-statement/scripts/render_intent_statement.py"
    spec = importlib.util.spec_from_file_location("house", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def copy_button(text, label):
    return (f'<button class="copy" type="button" data-copy="{html.escape(text)}" '
            f'aria-label="Copy {html.escape(label)}">Copy</button>')


def command(text, label):
    return f'<div class="cmd"><code>{html.escape(text)}</code>{copy_button(text, label)}</div>'


def skill_section(i, s, hue):
    e = {k: html.escape(v) for k, v in s.items()}
    handoff = f'<dt>Hands on</dt><dd>{e["next"]}</dd>' if s["next"] else ""
    return f"""<section class="skill" id="{e['id']}" style="--hue:{hue}">
<div>
<div class="skill-head"><span class="step hue">{i}</span><h2>{e['name']}</h2></div>
<p class="tagline">{e['tagline']}</p>
<p class="prose">{e['what']}</p>
<div class="say"><p><small>Try saying</small>{e['prompt']}</p>{copy_button(s['prompt'], s['name'] + ' prompt')}</div>
<dl class="facts"><dt>Use it when</dt><dd>{e['when']}</dd><dt>You get</dt><dd>{e['makes']}</dd>{handoff}</dl>
</div>
<div>
<div class="shot"><iframe src="examples/{e['page']}" data-focus="{e['focus']}" title="{e['name']} example preview" loading="lazy" tabindex="-1" aria-hidden="true" inert></iframe>
<a href="examples/{e['page']}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true"></a></div>
<p class="story"><b>What it finds:</b> {e['story']}</p>
<div class="links"><a class="open" href="examples/{e['page']}" target="_blank" rel="noopener">Open the full {e['name']} example</a></div>
</div>
</section>"""


def page(house):
    def hue(s):
        return house.HOUSE_METHOD_HUES[s["name"].replace("Initial ", "")]

    chain = "".join(f'<li style="--hue:{hue(s)}"><a href="#{s["id"]}"><b>{i}. {html.escape(s["name"])}</b>'
                    f'<span>{html.escape(s["tagline"])}</span></a></li>' for i, s in enumerate(SKILLS, 1))
    sections = "\n".join(skill_section(i, s, hue(s)) for i, s in enumerate(SKILLS, 1))
    zips = "".join(f'<li><a href="{REPO_URL}/releases/latest/download/{s["id"]}.zip">{html.escape(s["name"])}</a></li>'
                   for s in SKILLS)
    questions = "".join(f"<div><dt>{html.escape(q)}</dt><dd>{html.escape(a)}</dd></div>" for q, a in QUESTIONS)
    header = house.house_header("DESIGN METHODS TOOLKIT FOR CLAUDE", "From a wide market scan to one committed direction",
                                "Five Claude skills for deciding what to build next. Describe your question in plain "
                                "words and get a finished page you can share.")
    return f"""<!DOCTYPE html>
<html lang="en"><head>
{house.HOUSE_META}
<title>Design Methods Toolkit for Claude</title>
<meta name="description" content="{html.escape(DESCRIPTION)}">
<meta property="og:title" content="Design Methods Toolkit for Claude">
<meta property="og:description" content="{html.escape(DESCRIPTION)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE_URL}">
<link rel="canonical" href="{SITE_URL}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Ccircle cx='16' cy='16' r='12' fill='%23FF5A45'/%3E%3C/svg%3E">
{house.HOUSE_HEAD_JS}
<style>
{house.HOUSE_CSS}{SITE_CSS}</style>
</head>
<body>
{house.HOUSE_TOGGLE_HTML}
<main class="site">
<header>{header}
<div class="actions"><a class="btn primary" href="#install">Install</a><a class="btn" href="#buzz-report">See the examples</a><a class="btn" href="{REPO_URL}">View on GitHub</a></div>
</header>
<nav aria-label="The five skills"><ol class="chain">{chain}</ol></nav>
<p class="chain-note">Steps 2 and 3 can run in either order. Every skill also works on its own.</p>
<p class="chain-note"><b>The examples below follow one question through all five steps:</b> what should a scheduling company build first to keep small clinics full? The company is fictional, and the sources are real.</p>
{sections}
<section class="section" id="install"><h2>Install</h2>
<div class="install">
<div class="card"><h3 class="card-title">Claude app</h3>
<ol><li>Open <b>Customize</b>, then <b>Plugins</b>.</li><li>Choose <b>Add</b>, <b>Add marketplace</b>, then <b>Add from a repository</b>.</li><li>Paste the repository name below.</li><li>Install <b>design-methods</b>.</li></ol>
{command(REPO, 'repository name')}
<p style="margin-top:12px">Turn on <b>Code execution and file creation</b> in Settings &gt; Capabilities. On a Team or Enterprise plan, an admin may need to allow it.</p></div>
<div class="card"><h3 class="card-title">Claude Code</h3>
<p>Run these two commands.</p>
{command(f'/plugin marketplace add {REPO}', 'first command')}
{command('/plugin install design-methods@design-methods-toolkit', 'second command')}
<p style="margin-top:12px">To come back to this page later, run <code>/design-methods:guide</code>.</p></div>
<div class="card"><h3 class="card-title">Just one skill</h3>
<p>Download its ZIP, then in the Claude app choose <b>Plugins</b>, <b>Add</b>, <b>Upload plugin</b>. ZIPs don't update themselves.</p>
<ul class="zips">{zips}</ul></div>
</div></section>
<section class="section"><h2>Questions</h2><dl class="qa">{questions}</dl></section>
<footer class="note">Methods from Vijay Kumar, <em>101 Design Methods</em> (Wiley). This independent adaptation isn't affiliated with or endorsed by the author or publisher. Free under the <a href="{REPO_URL}/blob/main/LICENSE">MIT license</a>.</footer>
</main>
<div id="status" class="sr" role="status"></div>
{house.HOUSE_THEME_JS}
{SITE_JS}
</body></html>
"""


def build(out_dir):
    out_dir = pathlib.Path(out_dir)
    render_examples.render_all(out_dir / "examples")
    (out_dir / "index.html").write_text(page(load_house()), encoding="utf-8")


if __name__ == "__main__":
    target = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_site"
    build(target)
    print(target / "index.html")
