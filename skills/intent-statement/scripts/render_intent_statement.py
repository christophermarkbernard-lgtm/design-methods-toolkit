#!/usr/bin/env python3
"""
Render an Intent Statement (Vijay Kumar, 101 Design Methods, method 1.14) as a
single self-contained HTML page in the toolkit house style shared by all five
renderers.

The Intent Statement is the "Sense Intent" deliverable that turns innovation
opportunities surfaced by upstream methods (a Trends Matrix, a Buzz Report, a Convergence Map,
an Initial Opportunity Map, or the PM's own knowledge) into one committed, sharable statement of where the
team intends to head. The book states it as a short paragraph backed by a
six-part rationale card (Problem / Audience / Failures / New Value /
Opportunity / Risk) — the CeaseFire Chicago example — plus a point-of-view
narrative and a Limitations / Intentions / Aspirations breakdown.

Layout, top to bottom:
  1. Hero — the committed intent statement itself (Step 5).
  2. Point of view — the stance the team took (Step 3).
  3. The rationale — six framework cards (Problem/Audience/Failures/New Value/
     Opportunity/Risk), the heart of the deliverable.
  4. Framing the intent — the five Step 4 questions and their answers.
  5. Scoping the opportunity — Limitations / Intentions / Aspirations (Step 2).
  6. Opportunities reviewed — the candidates from upstream methods (Step 1),
     each tagged with where it came from, the chosen one(s) highlighted.
  7. Sources: auto-collected from any item carrying a source_url.

Usage:
    python render_intent_statement.py spec.json output.html

See the schema block in SKILL.md for the JSON spec format.
"""
import json
import sys
import html
import re

# ==== TOOLKIT HOUSE STYLE v1 ====
# Shared byte for byte by every renderer in the 101 Design Methods toolkit
# (Buzz Report, Trends Matrix, Convergence Map, Initial Opportunity Map, Intent
# Statement). It owns the tokens, type, layout, shared components, theme toggle,
# and print rules that make the five pages one family. Each renderer adds only
# its own visualization CSS after HOUSE_CSS. To change the family look, edit this
# block in all five skills at once and keep them identical.

HOUSE_HUES = {  # data hues, the same everywhere; series order is coral, amber, green, blue
    "coral": "#FF5A45", "amber": "#F2B84B", "green": "#34D399", "blue": "#5B9DFF",
    "violet": "#A78BFA", "teal": "#2DD4BF", "gray": "#9CA3AF",
}
HOUSE_SERIES = [HOUSE_HUES[k] for k in ("coral", "amber", "green", "blue")]
HOUSE_METHOD_HUES = {  # one identity hue per source, wherever a page tags where something came from
    "Buzz Report": HOUSE_HUES["amber"], "Trends Matrix": HOUSE_HUES["violet"],
    "Convergence Map": HOUSE_HUES["blue"], "Opportunity Map": HOUSE_HUES["teal"],
    "Intent Statement": HOUSE_HUES["coral"], "PM input": HOUSE_HUES["green"],
}

_HOUSE_DARK = (
    "color-scheme:dark; --font:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif; "
    "--page-bg:#0B0D12; --glow:rgba(255,90,69,0.14); --ink:#F5F5F7; --muted:#9CA3AF; --hint:#7F8694; "
    "--body-text:#D7DAE0; --body-text-2:#B7BCC6; --link:#9DB4D9; "
    "--accent:#FF5A45; --accent-text:#FF9C86; --accent-ink:#FFD9CE; --on-accent:#0B0D12; "
    "--accent-bg:rgba(255,90,69,0.08); --accent-border:rgba(255,90,69,0.45); "
    "--accent-soft-bg:rgba(255,90,69,0.10); --accent-soft-border:rgba(255,90,69,0.30); "
    "--card-bg:rgba(255,255,255,0.035); --wash:rgba(255,255,255,0.02); --field-bg:rgba(255,255,255,0.06); "
    "--surface:rgba(20,22,28,0.94); --band:#151820; --band-2:#12151C; "
    "--border:rgba(255,255,255,0.10); --border-2:rgba(255,255,255,0.16); --border-soft:rgba(255,255,255,0.06); "
    "--shadow:rgba(0,0,0,0.40); --shadow-strong:rgba(0,0,0,0.55); --halo:#0B0D12; --toggle-bg:rgba(20,22,28,0.92); "
    "--line-neutral:rgba(255,255,255,0.40); --grid-ink:#FFFFFF; --focus-glow:rgba(255,255,255,0.40); --dim-opacity:0.2; "
    "--sig-strong:#FF9C86; --sig-strong-bg:rgba(255,90,69,0.16); --sig-strong-bd:rgba(255,90,69,0.50); "
    "--sig-moderate:#F2B84B; --sig-moderate-bg:rgba(242,184,75,0.14); --sig-moderate-bd:rgba(242,184,75,0.45); "
    "--sig-weak:#B7BCC6; --sig-weak-bg:rgba(156,163,175,0.12); --sig-weak-bd:rgba(156,163,175,0.40);"
)
_HOUSE_LIGHT = (
    "color-scheme:light; "
    "--page-bg:#F6F7F9; --glow:rgba(216,65,47,0.06); --ink:#1B2430; --muted:#64707F; --hint:#687180; "
    "--body-text:#3A4553; --body-text-2:#5A6472; --link:#2C5AA0; "
    "--accent:#D8412F; --accent-text:#C0392B; --accent-ink:#8A2C1E; --on-accent:#FFFFFF; "
    "--accent-bg:rgba(216,65,47,0.07); --accent-border:rgba(216,65,47,0.40); "
    "--accent-soft-bg:rgba(216,65,47,0.08); --accent-soft-border:rgba(216,65,47,0.28); "
    "--card-bg:#FFFFFF; --wash:rgba(15,23,42,0.02); --field-bg:rgba(15,23,42,0.05); "
    "--surface:#FFFFFF; --band:#ECEEF2; --band-2:#F1F3F6; "
    "--border:rgba(15,23,42,0.10); --border-2:rgba(15,23,42,0.16); --border-soft:rgba(15,23,42,0.07); "
    "--shadow:rgba(15,23,42,0.10); --shadow-strong:rgba(15,23,42,0.18); --halo:#F6F7F9; --toggle-bg:#FFFFFF; "
    "--line-neutral:rgba(0,0,0,0.28); --grid-ink:#0F172A; --focus-glow:rgba(15,23,42,0.35); "
    "--sig-strong:#B4321F; --sig-strong-bg:rgba(216,65,47,0.10); --sig-strong-bd:rgba(216,65,47,0.45); "
    "--sig-moderate:#8A5A00; --sig-moderate-bg:rgba(202,138,4,0.12); --sig-moderate-bd:rgba(202,138,4,0.45); "
    "--sig-weak:#4B5563; --sig-weak-bg:rgba(100,112,127,0.10); --sig-weak-bd:rgba(100,112,127,0.35);"
)
# Text set in a data hue reads fine on dark but washes out on light, so in light
# mode .hue text is mixed toward black. Fills and borders keep the pure hue.
_HOUSE_HUE_LIGHT = ".hue{color:var(--hue);color:color-mix(in srgb,var(--hue) 60%,#000)}"

_HOUSE_BASE = """
*{box-sizing:border-box}
body{margin:0;padding:56px 32px 72px;background:radial-gradient(ellipse 900px 500px at 12% 0%,var(--glow),transparent 60%),var(--page-bg);font-family:var(--font);color:var(--ink);-webkit-text-size-adjust:100%}
button{font-family:inherit}
a:focus-visible,button:focus-visible,[tabindex]:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
#theme-btn{position:fixed;top:16px;right:16px;z-index:200;width:38px;height:38px;border-radius:50%;background:var(--toggle-bg);border:1px solid var(--border-2);color:var(--ink);display:flex;align-items:center;justify-content:center;padding:0;cursor:pointer;box-shadow:0 2px 10px var(--shadow)}
#theme-btn:hover{border-color:var(--accent)}
#theme-btn .ic{width:17px;height:17px}
#theme-btn .ic-moon{display:none} #theme-btn .ic-sun{display:block}
:root[data-theme="light"] #theme-btn .ic-sun{display:none} :root[data-theme="light"] #theme-btn .ic-moon{display:block}
@media (prefers-color-scheme:light){:root:not([data-theme="dark"]) #theme-btn .ic-sun{display:none} :root:not([data-theme="dark"]) #theme-btn .ic-moon{display:block}}
.kicker-row{display:flex;justify-content:center}
.kicker{display:inline-flex;align-items:center;gap:8px;border:1px solid var(--accent-border);background:var(--accent-bg);color:var(--accent-text);border-radius:999px;padding:6px 16px;font-size:12px;font-weight:700;letter-spacing:0.08em;margin:0 0 22px}
.kicker::before{content:'';width:7px;height:7px;border-radius:50%;background:var(--accent)}
h1{font-weight:900;letter-spacing:-0.02em;font-size:34px;line-height:1.15;margin:0 auto 10px;max-width:900px;text-align:center;color:var(--ink)}
.subtitle{text-align:center;color:var(--muted);margin:0 auto 8px;font-size:15px;max-width:660px;line-height:1.5}
.hint{text-align:center;color:var(--hint);margin:0 auto 22px;font-size:12px;max-width:720px;line-height:1.5}
.legend{display:flex;justify-content:center;gap:8px 10px;flex-wrap:wrap;margin:0 auto 30px;max-width:980px}
.legend-chip{border:1px solid;border-radius:999px;padding:5px 14px;font-size:12.5px;font-weight:700}
.framing{display:grid;grid-template-columns:2fr 1fr;gap:14px;max-width:900px;margin:8px auto 18px}
.frame{background:var(--card-bg);border:1px solid var(--border);border-radius:12px;padding:12px 16px}
.frame:first-child{border-left:3px solid var(--accent)}
.frame dt{font-size:12px;font-weight:700;color:var(--muted);margin-bottom:4px}
.frame dd{margin:0;font-size:14.5px;line-height:1.5;color:var(--body-text)}
.wide{max-width:1320px;margin-left:auto;margin-right:auto}
.section{max-width:960px;margin:46px auto 0}
.section h2{font-weight:800;font-size:19px;color:var(--ink);margin:0 0 8px;display:flex;align-items:center;gap:10px}
.section h2::before{content:'';width:4px;height:20px;background:var(--accent);border-radius:2px;flex:0 0 auto}
.section h2+:not(.section-sub){margin-top:16px}
.section-sub{color:var(--muted);font-size:13px;line-height:1.5;margin:0 0 18px 14px}
.summary-text{font-size:14.5px;line-height:1.6;color:var(--body-text);margin:0 0 20px}
.empty{color:var(--hint);font-style:italic;font-size:13.5px}
.card{background:var(--card-bg);border:1px solid var(--border);border-radius:14px;padding:18px 20px}
.card-title{margin:0 0 8px;font-size:15.5px;font-weight:800;color:var(--ink)}
.prose{font-size:14.5px;line-height:1.65;color:var(--body-text);margin:0}
.opp-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}
.opp-card{position:relative;overflow:hidden;background:var(--card-bg);border:1px solid var(--border);border-radius:14px;padding:20px 18px 18px}
.opp-card::before{content:'';position:absolute;top:0;left:0;right:0;height:3px;background:linear-gradient(90deg,var(--accent),transparent)}
.opp-num{width:30px;height:30px;border-radius:8px;background:var(--accent-bg);border:1px solid var(--accent-border);color:var(--accent-text);font-weight:800;font-size:14px;display:flex;align-items:center;justify-content:center;margin-bottom:12px}
.opp-head{font-weight:800;font-size:15px;margin-bottom:6px;color:var(--ink)}
.opp-text{font-size:14px;line-height:1.55;color:var(--body-text)}
.deepdive-list{display:flex;flex-direction:column;gap:14px}
.deepdive-card{background:var(--card-bg);border:1px solid var(--border);border-radius:14px;padding:20px 22px}
.deepdive-head{display:flex;align-items:center;gap:10px;margin-bottom:10px}
.deepdive-num{width:26px;height:26px;border-radius:50%;background:var(--accent);color:var(--on-accent);font-weight:800;font-size:13px;display:flex;align-items:center;justify-content:center;flex:0 0 auto}
.deepdive-title{font-weight:800;font-size:16px;color:var(--ink)}
.deepdive-tags{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 12px 36px}
.deepdive-text{font-size:14.5px;line-height:1.65;color:var(--body-text);margin:0 0 0 36px}
.tag-pill{border:1px solid;border-radius:999px;padding:2px 10px;font-size:11px;font-weight:700}
.quad-pill{margin-left:auto;border:1px solid var(--border-2);border-radius:999px;padding:3px 10px;font-size:11px;color:var(--muted)}
.tag{display:inline-flex;align-items:center;border:1px solid var(--border-2);border-radius:999px;padding:2px 10px;font-size:11px;font-weight:700;color:var(--muted);white-space:nowrap}
.tags{display:flex;gap:6px;flex-wrap:wrap}
.basis-tag{display:inline-flex;align-items:center;border:1px dashed var(--border-2);border-radius:999px;padding:1px 8px;font-size:11.5px;font-style:italic;color:var(--muted);white-space:nowrap}
.sig{display:inline-flex;align-items:center;border:1px solid;border-radius:999px;padding:2px 10px;font-size:11px;font-weight:800;white-space:nowrap}
.sig-strong{color:var(--sig-strong);background:var(--sig-strong-bg);border-color:var(--sig-strong-bd)}
.sig-moderate{color:var(--sig-moderate);background:var(--sig-moderate-bg);border-color:var(--sig-moderate-bd)}
.sig-weak{color:var(--sig-weak);background:var(--sig-weak-bg);border-color:var(--sig-weak-bd)}
.legend.key{gap:8px 14px;font-size:12px;color:var(--muted)}
.legend.key>span{display:inline-flex;align-items:center;gap:6px}
.detail-list{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:8px}
.detail-list li{font-size:13.5px;line-height:1.5;color:var(--body-text)}
.detail-list a{color:inherit;text-decoration:underline dotted}
.detail-row-empty{color:var(--hint);font-style:italic}
.row-icon{margin-right:6px;font-weight:800}
.cite{margin-left:2px}
.cite,.cite a{color:var(--accent-text);font-weight:800;text-decoration:none}
.cite:hover,.cite a:hover{text-decoration:underline}
.citations-list{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:4px}
.citations-list li{display:flex;align-items:baseline;gap:10px;font-size:13px;padding:8px 0;border-bottom:1px solid var(--border-soft)}
.cite-num{flex:0 0 auto;min-width:22px;color:var(--accent-text);font-weight:800;font-size:12px}
.src-name{flex:0 1 auto;color:var(--body-text);font-weight:700}
.citations-list a{color:var(--link);word-break:break-all;text-decoration:underline dotted}
.note{max-width:960px;margin:32px auto 0;font-size:12px;color:var(--muted);border-top:1px solid var(--border);padding-top:16px;line-height:1.6}
.hue{color:var(--hue)}
@media (max-width:720px){body{padding:48px 16px 56px} h1{font-size:27px} .framing{grid-template-columns:1fr} .deepdive-text,.deepdive-tags{margin-left:0}}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{transition:none !important;animation:none !important}}
@media print{body{background:var(--page-bg);background-image:none;-webkit-print-color-adjust:exact;print-color-adjust:exact} #theme-btn,.hint{display:none !important}}
"""

HOUSE_CSS = (
    ":root{" + _HOUSE_DARK + "}\n"
    ":root[data-theme=\"light\"]{" + _HOUSE_LIGHT + "}\n"
    "@media (prefers-color-scheme:light){:root:not([data-theme=\"dark\"]){" + _HOUSE_LIGHT + "}}\n"
    "@media print{:root,:root[data-theme]{" + _HOUSE_LIGHT + "}}\n"
    + _HOUSE_BASE
    + ":root[data-theme=\"light\"] " + _HOUSE_HUE_LIGHT + "\n"
    + "@media (prefers-color-scheme:light){:root:not([data-theme=\"dark\"]) " + _HOUSE_HUE_LIGHT + "}\n"
    + "@media print{" + _HOUSE_HUE_LIGHT + "}\n"
)

HOUSE_META = ('<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
              '<meta name="color-scheme" content="dark light">')

# One storage key for the whole family, so a reader's light/dark choice carries across every page.
HOUSE_HEAD_JS = ("<script>(function(){try{var s=localStorage.getItem('toolkit-theme');"
                 "if(s==='light'||s==='dark')document.documentElement.setAttribute('data-theme',s);}catch(e){}})();</script>")

HOUSE_TOGGLE_HTML = (
    '<button id="theme-btn" type="button" aria-label="Switch between light and dark theme" aria-pressed="false" title="Toggle theme">'
    '<svg class="ic ic-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A8.5 8.5 0 1 1 11.2 3a6.5 6.5 0 0 0 9.8 9.8z"/></svg>'
    '<svg class="ic ic-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M18.4 5.6 17 7M7 17l-1.4 1.4"/></svg>'
    '</button>'
)

HOUSE_THEME_JS = """<script>
(function () {
  var root = document.documentElement, btn = document.getElementById('theme-btn');
  function current() {
    var t = root.getAttribute('data-theme');
    if (t) return t;
    return (window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches) ? 'light' : 'dark';
  }
  function paint(t) { if (btn) btn.setAttribute('aria-pressed', t === 'dark' ? 'true' : 'false'); }
  if (btn) btn.addEventListener('click', function () {
    var next = current() === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    try { localStorage.setItem('toolkit-theme', next); } catch (e) {}
    paint(next);
  });
  paint(current());
})();
</script>"""


def house_safe_url(value):
    """Only http(s) links are ever written into an href."""
    import re as _re
    v = value.strip() if isinstance(value, str) else ""
    return v if _re.match(r"^https?://", v, _re.I) else ""


def house_header(kicker, title, subtitle_html=""):
    """Kicker, title, subtitle: the same opening on every page. kicker and title are
    plain text; subtitle_html must already be escaped."""
    import html as _h
    sub = f'<div class="subtitle">{subtitle_html}</div>' if subtitle_html else ""
    return (f'<div class="kicker-row"><div class="kicker">{_h.escape(kicker)}</div></div>'
            f'<h1>{_h.escape(title)}</h1>{sub}')


def house_sources(entries, sub="Every source cited above, numbered in order of first appearance."):
    """The shared Sources section. entries: list of (url, label) in citation order;
    the list item ids are cite-1, cite-2, ... so [N] markers can link to them."""
    import html as _h
    items = []
    for i, (url, label) in enumerate(entries, start=1):
        url = house_safe_url(url)
        if not url:
            continue
        name = f'<span class="src-name">{_h.escape(label)}</span>' if label else ""
        items.append(f'<li id="cite-{i}"><span class="cite-num">{i}</span>{name}'
                     f'<a href="{_h.escape(url)}" target="_blank" rel="noopener noreferrer">{_h.escape(url)}</a></li>')
    if not items:
        return ""
    return (f'<div class="section"><h2>Sources</h2><div class="section-sub">{_h.escape(sub)}</div>'
            f'<ol class="citations-list">{"".join(items)}</ol></div>')


def house_note(method, number, key_html=""):
    """Footer: an optional key to the page's glyphs, then the method credit."""
    credit = f'{method} method, Vijay Kumar, <em>101 Design Methods</em> ({number})'
    return f'<div class="note">{key_html + " &middot; " if key_html else ""}{credit}</div>'
# ==== END TOOLKIT HOUSE STYLE v1 ====


# House-style accent palette (coral, amber, green, blue) — same order and
# hexes as the Convergence Map renderer so the two skills sit together.

PALETTE = HOUSE_SERIES  # shared data hues, same order on every page
INK = "var(--ink)"
MUTED = "var(--muted)"
ACCENT = HOUSE_HUES["coral"]

_COLOR_RE = re.compile(r'^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$|^(?:rgb|rgba|hsl|hsla)\([0-9.,%\s]+\)$')

# The six rationale slots, in book order, with an icon and a palette color each.

FRAMEWORK_SLOTS = [
    ("problem",   "Problem",   "◆", HOUSE_HUES["coral"]),
    ("audience",  "Audience",  "◉", HOUSE_HUES["blue"]),
    ("failures",  "Failures",  "⚑", HOUSE_HUES["amber"]),
    ("new_value", "New Value", "✦", HOUSE_HUES["green"]),
    ("opportunity", "Opportunity", "◇", HOUSE_HUES["coral"]),
    ("risk",      "Risk",      "⚠", HOUSE_HUES["amber"]),
]

# The five Step-4 framing questions, in book order.

FRAMING_QUESTIONS = [
    ("customer",     "Who is the customer?"),
    ("needs",        "What are their needs?"),
    ("opportunities", "What are the opportunities?"),
    ("new_values",   "What new values can be created?"),
    ("risks",        "What are the risks?"),
]

# Provenance tags for opportunities reviewed in Step 1. Each upstream method in
# the toolkit gets its own color so the mix of sources is visible at a glance.

ORIGIN_STYLE = HOUSE_METHOD_HUES  # source identity hues shared across the toolkit
VIZ_CSS = """
/* Intent Statement visualization: the committed-intent hero and the rationale cards */
.hero{max-width:820px;margin:0 auto;position:relative;overflow:hidden;background:linear-gradient(180deg,var(--accent-soft-bg),var(--card-bg));border:1px solid var(--accent-soft-border);border-radius:18px;padding:34px 40px 36px}
.hero::before{content:'';position:absolute;top:0;left:0;right:0;height:4px;background:linear-gradient(90deg,var(--accent),#F2B84B,transparent)}
.hero-eyebrow{font-size:11px;font-weight:800;letter-spacing:0.14em;text-transform:uppercase;color:var(--accent-text);margin-bottom:12px}
.hero-text{font-size:21px;line-height:1.55;color:var(--ink);font-weight:600;margin:0}
.subtitle+.hero{margin-top:26px}
.pov-text{font-size:15.5px;line-height:1.7;color:var(--body-text);margin:0}
.fw-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}
.fw-card{background:var(--card-bg);border:1px solid var(--border);border-top:3px solid;border-radius:14px;padding:18px 20px 20px}
.fw-head{display:flex;align-items:center;gap:9px;margin-bottom:10px}
.fw-icon{font-size:15px}
.fw-label{font-size:11px;font-weight:800;letter-spacing:0.09em;text-transform:uppercase}
.fw-text{font-size:14px;line-height:1.6;color:var(--body-text);margin:0}
.qa-list{display:flex;flex-direction:column;gap:12px}
.qa{display:grid;grid-template-columns:220px 1fr;gap:18px;background:var(--card-bg);border:1px solid var(--border);border-radius:12px;padding:16px 20px}
.qa-q{font-size:13.5px;font-weight:700;color:var(--accent-text);line-height:1.45}
.qa-a{font-size:14px;line-height:1.6;color:var(--body-text)}
.clarity-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}
.clarity-card{background:var(--card-bg);border:1px solid var(--border);border-top:3px solid;border-radius:14px;padding:18px 20px}
.clarity-card h4{margin:0 0 2px;font-size:14px;font-weight:800}
.clarity-sub{font-size:11.5px;color:var(--muted);margin-bottom:12px}
.clarity-card .detail-list li{display:flex;gap:7px;align-items:baseline}
.src-list{display:flex;flex-direction:column;gap:10px}
.src-row{display:flex;align-items:center;gap:12px;background:var(--card-bg);border:1px solid var(--border);border-radius:12px;padding:12px 16px}
.src-row.is-chosen{border-color:var(--accent-border);background:var(--accent-bg)}
.src-origin{flex:0 0 auto;border:1px solid;border-radius:999px;padding:3px 11px;font-size:11px;font-weight:700;white-space:nowrap}
.src-text{flex:1 1 auto;font-size:13.5px;line-height:1.5;color:var(--body-text)}
.chosen-badge{flex:0 0 auto;background:var(--accent);color:var(--on-accent);border-radius:999px;padding:2px 10px;font-size:10px;font-weight:800;letter-spacing:0.06em}
@media (max-width:640px){.qa{grid-template-columns:1fr;gap:6px} .hero{padding:26px 22px 28px}}
"""


def safe_color(value, fallback):
    if isinstance(value, str) and _COLOR_RE.match(value.strip()):
        return value.strip()
    return fallback

def esc(s):
    return html.escape(str(s))

def load_spec(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def render(spec, out_path):
    # --- citations: every sourced item gets a numbered [N] marker (assigned in
    # first-appearance order) linking down to a de-duplicated list at the end.
    citation_order = []
    citation_index = {}

    def cite_marker(source_url):
        # Only http(s) links become citations, so a javascript: or data: URL in a
        # spec can never turn into a clickable link on the page.
        source_url = source_url.strip() if isinstance(source_url, str) else ""
        if not re.match(r'^https?://', source_url, re.I):
            return ""
        if not source_url:
            return ""
        if source_url not in citation_index:
            citation_index[source_url] = len(citation_order) + 1
            citation_order.append(source_url)
        num = citation_index[source_url]
        return f'<sup class="cite"><a href="#cite-{num}">[{num}]</a></sup>'

    def field(obj, default=""):
        """A framework slot may be a plain string or {text, source_url}."""
        if isinstance(obj, dict):
            return esc(obj.get("text", default)) + cite_marker(obj.get("source_url"))
        if obj is None:
            return esc(default)
        return esc(obj)

    title = esc(spec.get("title", "Intent Statement"))
    subtitle = esc(spec.get("subtitle", "A committed direction for the innovation effort"))
    kicker = esc(spec.get("kicker", "INTENT STATEMENT · METHOD 1.14"))
    statement = spec.get("statement", "")
    point_of_view = spec.get("point_of_view", "")

    # --- 3. rationale cards ---
    framework = spec.get("framework", {}) or {}
    fw_cards = []
    for key, label, icon, color in FRAMEWORK_SLOTS:
        val = framework.get(key)
        if not val:
            continue
        fw_cards.append(f'''
        <div class="fw-card" style="border-top-color:{color};">
          <div class="fw-head"><span class="fw-icon hue" style="--hue:{color}">{icon}</span>
            <span class="fw-label hue" style="--hue:{color}">{esc(label)}</span></div>
          <p class="fw-text">{field(val)}</p>
        </div>''')
    fw_html = "".join(fw_cards) if fw_cards else '<p class="empty">No rationale captured yet.</p>'

    # --- 4. framing Q&A ---
    framing = spec.get("framing", {}) or {}
    framing_rows = []
    for key, question in FRAMING_QUESTIONS:
        ans = framing.get(key)
        if not ans:
            continue
        framing_rows.append(f'''
        <div class="qa">
          <div class="qa-q">{esc(question)}</div>
          <div class="qa-a">{field(ans)}</div>
        </div>''')
    framing_html = "".join(framing_rows)

    # --- 5. clarity: limitations / intentions / aspirations ---
    clarity = spec.get("clarity", {}) or {}
    clarity_cols = [
        ("limitations", "Limitations", "What are the constraints?", HOUSE_HUES["amber"]),
        ("intentions",  "Intentions",  "What should be the goals?",  HOUSE_HUES["green"]),
        ("aspirations", "Aspirations", "What would be nice to have?", HOUSE_HUES["blue"]),
    ]
    clarity_html_parts = []
    for key, label, sub, color in clarity_cols:
        items = clarity.get(key) or []
        if items:
            rows = "".join(
                f'<li><span class="row-icon hue" style="--hue:{color}">›</span>'
                f'{(esc(it["text"]) + cite_marker(it.get("source_url"))) if isinstance(it, dict) else esc(it)}</li>'
                for it in items
            )
        else:
            rows = '<li class="detail-row-empty">None captured</li>'
        clarity_html_parts.append(f'''
        <div class="clarity-card" style="border-top-color:{color};">
          <h4 class="hue" style="--hue:{color}">{esc(label)}</h4>
          <div class="clarity-sub">{esc(sub)}</div>
          <ul class="detail-list">{rows}</ul>
        </div>''')
    clarity_html = "".join(clarity_html_parts)

    # --- 6. opportunities reviewed (Step 1) ---
    sources = spec.get("sources_considered", []) or []
    opp_rows = []
    for s in sources:
        origin = s.get("origin", "PM input")
        color = ORIGIN_STYLE.get(origin, HOUSE_HUES["gray"])
        chosen = bool(s.get("chosen"))
        chosen_cls = " is-chosen" if chosen else ""
        chosen_badge = '<span class="chosen-badge">CHOSEN</span>' if chosen else ""
        text = esc(s.get("text", "")) + cite_marker(s.get("source_url"))
        opp_rows.append(f'''
        <div class="src-row{chosen_cls}">
          <span class="src-origin hue" style="border-color:{color}66; --hue:{color}; background:{color}14;">{esc(origin)}</span>
          <span class="src-text">{text}</span>
          {chosen_badge}
        </div>''')
    sources_html = "".join(opp_rows)

    # --- 7. citations ---
    citations_section_html = house_sources(
        [(url, "") for url in citation_order],
        "Every source cited above, numbered in order of first appearance. PM-supplied material isn't listed, only claims sourced from the web or carried from an upstream method's citations.")
    note_html = house_note("Intent Statement", "1.14",
        "◆ problem &middot; ◉ audience &middot; ⚑ failures &middot; ✦ new value &middot; ◇ opportunity &middot; ⚠ risk &middot; <sup>[N]</sup> links to Sources")

    # --- optional sections wrappers ---
    pov_section = ""
    if point_of_view:
        pov_section = f'''
  <div class="section">
    <h2>Point of view</h2>
    <div class="section-sub">The stance the team took across the candidate opportunities — the position this intent commits to (Step 3).</div>
    <p class="pov-text">{esc(point_of_view)}</p>
  </div>'''

    framing_section = ""
    if framing_html:
        framing_section = f'''
  <div class="section">
    <h2>Framing the intent</h2>
    <div class="section-sub">The five questions the book uses to frame an initial innovation intent so stakeholders share one understanding of the goals (Step 4).</div>
    <div class="qa-list">{framing_html}</div>
  </div>'''

    clarity_section = ""
    if any((clarity.get(k) for k, *_ in clarity_cols)):
        clarity_section = f'''
  <div class="section">
    <h2>Scoping the opportunity</h2>
    <div class="section-sub">Opportunities can be boundless in early exploration; this bounds them — constraints, goals, and wishes (Step 2).</div>
    <div class="clarity-grid">{clarity_html}</div>
  </div>'''

    sources_section = ""
    if sources_html:
        sources_section = f'''
  <div class="section">
    <h2>Opportunities reviewed</h2>
    <div class="section-sub">The candidate opportunities this intent was drawn from, tagged with where each came from. The chosen one(s) are what the statement above commits to (Step 1).</div>
    <div class="src-list">{sources_html}</div>
  </div>'''

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
{HOUSE_META}
<title>{title}</title>
{HOUSE_HEAD_JS}
<style>
{HOUSE_CSS}{VIZ_CSS}</style>
</head>
<body>
  {HOUSE_TOGGLE_HTML}
  <div class="kicker-row"><div class="kicker">{kicker}</div></div>
  <h1>{title}</h1>
  <div class="subtitle">{subtitle}</div>

  <div class="hero">
    <div class="hero-eyebrow">The intent</div>
    <p class="hero-text">{esc(statement) if statement else "No intent statement drafted yet."}</p>
  </div>
{pov_section}
  <div class="section">
    <h2>The rationale</h2>
    <div class="section-sub">The six-part case behind the intent — the frame the book uses in the CeaseFire Chicago example.</div>
    <div class="fw-grid">{fw_html}</div>
  </div>
{framing_section}
{clarity_section}
{sources_section}
{citations_section_html}

  {note_html}
{HOUSE_THEME_JS}
</body>
</html>"""

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(page)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python render_intent_statement.py <spec.json> <output.html>")
        sys.exit(1)
    spec_data = load_spec(sys.argv[1])
    render(spec_data, sys.argv[2])
    print(f"Wrote {sys.argv[2]}")
