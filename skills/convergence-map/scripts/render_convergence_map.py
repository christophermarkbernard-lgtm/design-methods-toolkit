#!/usr/bin/env python3
"""
Render a Convergence Map (Vijay Kumar, 101 Design Methods, method 1.10) as a
single self-contained HTML page, in the toolkit house style shared by all
five renderers, with an interactive SVG Sankey-style flow
diagram: topics on the left, overlaps in the middle, opportunities on the
right, connected by curved flows colored by source topic.

This is an alternate layout to the Venn-style renderer. It trades the
"shared space" intuition of overlapping circles for a literal rendering of
the skill's own data model (topic -> overlap -> opportunity), which scales
cleanly to any number of topics or opportunities without the approximation
a 4-circle Venn diagram requires.

Every node (topic, overlap, or opportunity) is a click-to-expand pill:
clicking one dims everything else and highlights the flows connected to it,
so tracing "what does this opportunity draw from" is the core interaction.

Usage:
    python render_convergence_map.py spec.json output.html

See the Spec schema section of SKILL.md for the JSON spec format.
"""
import json
import sys
import html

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


# House-style accent palette (coral, amber, green, blue) — same order as the
# stat-card sequence in the reference deck.

PALETTE = HOUSE_SERIES  # shared data hues, same order on every page
INK = "var(--ink)"
MUTED = "var(--muted)"
ACCENT = "var(--accent)"
# theme-independent mid-gray for overlap chips/icons (reads on both themes,
# and never gets concatenated with a hex alpha suffix like the topic colors do)

NEUTRAL = HOUSE_HUES["gray"]

import re
_COLOR_RE = re.compile(r'^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$|^(?:rgb|rgba|hsl|hsla)\([0-9.,%\s]+\)$')

def safe_color(value, fallback):
    if isinstance(value, str) and _COLOR_RE.match(value.strip()):
        return value.strip()
    return fallback


_URL_OK = re.compile(r'^https?://', re.I)


def safe_url(value):
    """Only http(s) links become citations, so a javascript: or data: URL in a
    spec can never turn into a clickable link on the page."""
    if isinstance(value, str) and _URL_OK.match(value.strip()):
        return value.strip()
    return ""

VIZ_CSS = """
/* Convergence Map visualization: flow diagram, node pills, chips, written map detail */
.diagram-wrap{position:relative;max-width:980px;margin:0 auto}
.diagram-wrap svg{width:100%;height:auto;display:block}
.flow{transition:stroke-opacity .2s ease,stroke-width .2s ease}
.flow-neutral{stroke:var(--line-neutral)}
.flow-dim{stroke-opacity:0.06 !important}
.flow-active{stroke-opacity:0.95 !important;stroke-width:2.75 !important}
.anchor{position:absolute;transform:translate(-50%,-50%);text-align:center;width:200px;z-index:2}
.focusable{cursor:pointer;transition:opacity .2s ease}
.focusable.is-dimmed{opacity:var(--dim-opacity)}
.focusable.is-active{z-index:80}
.pill{display:inline-flex;align-items:center;gap:6px;background:var(--surface);border:1px solid var(--border-2);border-radius:999px;padding:8px 14px;font-size:12.5px;font-weight:700;color:var(--ink);box-shadow:0 2px 8px var(--shadow);transition:transform .2s ease,box-shadow .2s ease;max-width:100%}
.pill-node{width:100%;justify-content:center}
.pill-label{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pill-overlap{border-color:var(--border-2)}
.pill-opp-node{border-color:var(--accent-border);background:var(--accent-bg)}
.opp-badge{background:var(--accent);color:var(--on-accent);border-radius:999px;padding:1px 7px;font-size:11px;font-weight:800;flex:0 0 auto}
.is-active .pill{transform:scale(1.06);box-shadow:0 10px 30px var(--shadow-strong)}
.detail{max-height:0;opacity:0;overflow:hidden;pointer-events:none;transition:max-height .25s ease,opacity .2s ease,margin .25s ease}
.is-active .detail{max-height:1400px;overflow:visible;opacity:1;pointer-events:auto;margin-top:8px}
.chip-stack{display:flex;flex-direction:column;gap:5px;align-items:center}
.chip{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:4px 10px;font-size:11.5px;line-height:1.3;max-width:220px;color:var(--ink);box-shadow:0 2px 6px var(--shadow);text-align:left}
.chip a{color:inherit;text-decoration:underline dotted}
.chip-icon{margin-right:5px;font-weight:700}
.opp-node-text{font-size:12px;line-height:1.5;color:var(--body-text);text-align:left;margin:0 0 8px}
.opp-inline-wrap{display:flex;flex-direction:column;gap:5px;margin-top:6px}
.opp-inline{display:flex;gap:6px;align-items:flex-start;text-align:left;background:var(--accent-soft-bg);border:1px solid var(--accent-soft-border);border-radius:8px;padding:6px 9px;font-size:11.5px;line-height:1.4;color:var(--accent-ink)}
.opp-inline-num{flex:0 0 auto;width:16px;height:16px;border-radius:50%;background:var(--accent);color:var(--on-accent);font-size:10px;font-weight:800;display:flex;align-items:center;justify-content:center;margin-top:1px}
.detail-list-topics,.detail-list-overlaps{display:flex;flex-direction:column;gap:14px}
.detail-list-overlaps{margin-top:14px}
.detail-card{background:var(--card-bg);border:1px solid var(--border);border-left:3px solid;border-radius:10px;padding:18px 22px}
.detail-card h3{margin:0 0 8px;font-size:16px;font-weight:800;color:var(--ink)}
.detail-narrative{font-size:13.5px;line-height:1.6;color:var(--body-text-2);margin:0 0 14px}
.detail-columns{display:grid;grid-template-columns:1fr 1fr;gap:20px}
.detail-columns h4,.detail-card>ul+h4{font-size:11px;text-transform:uppercase;letter-spacing:0.06em;color:var(--muted);margin:0 0 8px;font-weight:700}
@media (max-width:640px){.detail-columns{grid-template-columns:1fr}}
@media print{.flow,.flow-dim{stroke-opacity:0.5 !important} .focusable.is-dimmed{opacity:1 !important} .pill,.chip,.opp-card,.deepdive-card,.detail-card{box-shadow:none !important}}
"""

# --- layout constants for the flow diagram -------------------------------

MARGIN_Y = 70
ROW_GAP = 150
NODE_HALF_W = 100
VB_W = 1040
COL_X = {"topic": 170, "overlap": 520, "opportunity": 870}

def load_spec(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def column_positions(count, max_rows, x):
    """Evenly space `count` node centers in a column, vertically centered
    against the tallest column (`max_rows`) so shorter columns don't hug
    the top."""
    if count == 0:
        return []
    top_pad = MARGIN_Y + (max_rows - count) * ROW_GAP / 2
    return [(x, top_pad + ROW_GAP * (i + 0.5)) for i in range(count)]

def esc(s):
    return html.escape(str(s))

def chip_html(icon, text, color, marker_html=""):
    label = esc(text)
    style = f'border-color:{color}55; background:{color}1a;'
    inner = f'<span class="chip-icon hue" style="--hue:{color}">{icon}</span>{label}{marker_html}'
    return f'<div class="chip" style="{style}">{inner}</div>'

def flow_path(x1, y1, x2, y2, color, from_fid, to_fid, neutral=False):
    cx1 = x1 + (x2 - x1) * 0.4
    cx2 = x1 + (x2 - x1) * 0.6
    d = f"M{x1:.1f},{y1:.1f} C{cx1:.1f},{y1:.1f} {cx2:.1f},{y2:.1f} {x2:.1f},{y2:.1f}"
    cls = "flow flow-neutral" if neutral else "flow"
    return (f'<path class="{cls}" data-from="{from_fid}" data-to="{to_fid}" '
            f'd="{d}" fill="none" stroke="{color}" stroke-width="1.75" stroke-opacity="0.5"/>')

def render(spec, out_path):
    topics = spec["topics"]
    n = len(topics)
    if n not in (2, 3, 4):
        raise ValueError("Convergence maps support 2-4 topics, got %d" % n)
    name_to_idx = {t["name"]: i for i, t in enumerate(topics)}
    colors = [safe_color(t.get("color"), PALETTE[i % len(PALETTE)]) for i, t in enumerate(topics)]

    # --- citations: every sourced item gets a numbered marker (assigned in
    # first-appearance order) that links down to a single de-duplicated
    # "Sources" list at the end of the report ---
    citation_order = []
    citation_index = {}

    def cite_marker(source_url):
        source_url = safe_url(source_url)
        if not source_url:
            return ""
        if source_url not in citation_index:
            citation_index[source_url] = len(citation_order) + 1
            citation_order.append(source_url)
        num = citation_index[source_url]
        return f'<sup class="cite"><a href="#cite-{num}">[{num}]</a></sup>'

    overlaps = spec.get("overlaps", [])
    opportunities = spec.get("opportunities", [])

    # valid overlaps are ones whose topic list resolves to >=2 real topics
    valid_overlaps = []
    for oi, ov in enumerate(overlaps):
        idxs = [name_to_idx[nm] for nm in ov["topics"] if nm in name_to_idx]
        if len(idxs) >= 2:
            valid_overlaps.append((oi, ov, idxs))

    overlap_key_to_pos = {}
    for pos, (oi, ov, idxs) in enumerate(valid_overlaps):
        key = frozenset(ov["topics"][i] for i in range(len(ov["topics"])) if ov["topics"][i] in name_to_idx)
        overlap_key_to_pos[key] = pos

    # --- match each opportunity to a topic or an overlap: single related
    # topic -> that topic; 2+ related topics that match an existing overlap
    # -> that overlap; anything else is "unmatched" and gets flows straight
    # from whichever topics it names ---
    opp_badges_for_topic = {i: [] for i in range(n)}
    opp_badges_for_overlap_pos = {pos: [] for pos in range(len(valid_overlaps))}
    unmatched_opportunities = []  # (k, opp, [topic idxs] or None)

    for k, opp in enumerate(opportunities, start=1):
        rel = [nm for nm in opp.get("related_topics", []) if nm in name_to_idx]
        if len(rel) == 1:
            opp_badges_for_topic[name_to_idx[rel[0]]].append((k, opp))
        elif len(rel) >= 2:
            key = frozenset(rel)
            if key in overlap_key_to_pos:
                opp_badges_for_overlap_pos[overlap_key_to_pos[key]].append((k, opp))
            else:
                unmatched_opportunities.append((k, opp, [name_to_idx[nm] for nm in rel]))
        else:
            unmatched_opportunities.append((k, opp, None))

    def opp_badge_html(pairs):
        if not pairs:
            return ""
        nums = ",".join(str(k) for k, _ in pairs)
        return f'<span class="opp-badge">{esc(nums)}</span>'

    def opp_detail_html(pairs):
        if not pairs:
            return ""
        rows = "".join(
            f'<div class="opp-inline"><span class="opp-inline-num">{k}</span>{esc(o["text"])}</div>'
            for k, o in pairs
        )
        return f'<div class="opp-inline-wrap">{rows}</div>'

    # --- headline for each opportunity, computed once and reused for both
    # the diagram node label and the deep-dive heading ---
    def opp_headline(opp):
        h = opp.get("headline")
        if h:
            return h
        text = opp["text"]
        return text[:60].rsplit(" ", 1)[0] + "…" if len(text) > 60 else text

    # --- layout: three columns, each vertically centered against the
    # tallest column so a map with e.g. 3 topics and 1 opportunity doesn't
    # leave the short columns hugging the top ---
    max_rows = max(n, len(valid_overlaps), len(opportunities), 1)
    vb_h = int(max_rows * ROW_GAP + MARGIN_Y * 2)

    topic_pos = column_positions(n, max_rows, COL_X["topic"])
    overlap_pos = column_positions(len(valid_overlaps), max_rows, COL_X["overlap"])
    opp_pos = column_positions(len(opportunities), max_rows, COL_X["opportunity"])

    topic_fid = {}
    overlap_fid = {}
    opp_fid = {}
    focus_id = 0

    overlay_html = []
    flows = []

    # --- topic nodes ---
    for i, t in enumerate(topics):
        focus_id += 1
        fid = f"fi-{focus_id}"
        topic_fid[i] = fid
        x, y = topic_pos[i]
        px, py = x / VB_W * 100, y / vb_h * 100
        trend_items = (t.get("trends") or [])[:3]
        innov_items = (t.get("innovations") or [])[:3]
        chips = "".join(chip_html("↗", it["text"], colors[i], cite_marker(it.get("source_url"))) for it in trend_items)
        chips += "".join(chip_html("✦", it["text"], colors[i], cite_marker(it.get("source_url"))) for it in innov_items)
        badges = opp_badges_for_topic[i]
        overlay_html.append(f'''
        <div class="anchor focusable" data-focus-id="{fid}" style="left:{px:.2f}%; top:{py:.2f}%;">
          <div class="pill pill-node" style="border-color:{colors[i]}66;">
            <span class="pill-label hue" style="--hue:{colors[i]}">{esc(t["name"])}</span>
            {opp_badge_html(badges)}
          </div>
          <div class="detail">
            <div class="chip-stack">{chips}</div>
            {opp_detail_html(badges)}
          </div>
        </div>''')

    # --- overlap nodes ---
    for pos, (oi, ov, idxs) in enumerate(valid_overlaps):
        focus_id += 1
        fid = f"fi-{focus_id}"
        overlap_fid[pos] = fid
        x, y = overlap_pos[pos]
        px, py = x / VB_W * 100, y / vb_h * 100
        items = ov.get("items", [])[:4]
        chips = "".join(chip_html("⬥", it["text"], NEUTRAL, cite_marker(it.get("source_url"))) for it in items)
        badges = opp_badges_for_overlap_pos[pos]
        overlay_html.append(f'''
        <div class="anchor focusable" data-focus-id="{fid}" style="left:{px:.2f}%; top:{py:.2f}%;">
          <div class="pill pill-node pill-overlap">
            <span class="pill-label">{esc(" × ".join(ov["topics"]))}</span>
            {opp_badge_html(badges)}
          </div>
          <div class="detail">
            <div class="chip-stack">{chips}</div>
            {opp_detail_html(badges)}
          </div>
        </div>''')
        for tidx in idxs:
            flows.append(flow_path(
                COL_X["topic"] + NODE_HALF_W, topic_pos[tidx][1],
                COL_X["overlap"] - NODE_HALF_W, y,
                colors[tidx], topic_fid[tidx], fid,
            ))

    # --- opportunity nodes (every opportunity always gets its own node) ---
    for k, opp in enumerate(opportunities, start=1):
        focus_id += 1
        fid = f"fi-{focus_id}"
        opp_fid[k] = fid
        x, y = opp_pos[k - 1]
        px, py = x / VB_W * 100, y / vb_h * 100
        rel = [nm for nm in opp.get("related_topics", []) if nm in name_to_idx]
        tags = "".join(
            f'<span class="tag-pill hue" style="border-color:{colors[name_to_idx[nm]]}66; --hue:{colors[name_to_idx[nm]]}">{esc(nm)}</span>'
            for nm in rel
        )
        overlay_html.append(f'''
        <div class="anchor focusable" data-focus-id="{fid}" style="left:{px:.2f}%; top:{py:.2f}%;">
          <div class="pill pill-node pill-opp-node">
            <span class="opp-inline-num">{k}</span>
            <span class="pill-label">{esc(opp_headline(opp))}</span>
          </div>
          <div class="detail">
            <p class="opp-node-text">{esc(opp["text"])}</p>
            {f'<div class="deepdive-tags" style="margin-left:0;">{tags}</div>' if tags else ""}
          </div>
        </div>''')

    # --- flows into each opportunity: from its matched overlap, or (if it
    # matched a single topic, or named topics with no matching overlap
    # entry) straight from whichever topics it names ---
    for pos in range(len(valid_overlaps)):
        for k, _opp in opp_badges_for_overlap_pos[pos]:
            ox, oy = overlap_pos[pos]
            tx, ty = opp_pos[k - 1]
            flows.append(flow_path(
                COL_X["overlap"] + NODE_HALF_W, oy,
                COL_X["opportunity"] - NODE_HALF_W, ty,
                "rgba(255,255,255,0.4)", overlap_fid[pos], opp_fid[k], neutral=True,
            ))
    for i in range(n):
        for k, _opp in opp_badges_for_topic[i]:
            tx, ty = topic_pos[i]
            ox, oy = opp_pos[k - 1]
            flows.append(flow_path(
                COL_X["topic"] + NODE_HALF_W, ty,
                COL_X["opportunity"] - NODE_HALF_W, oy,
                colors[i], topic_fid[i], opp_fid[k],
            ))
    for k, _opp, idxs in unmatched_opportunities:
        if not idxs:
            continue
        ox, oy = opp_pos[k - 1]
        for tidx in idxs:
            flows.append(flow_path(
                COL_X["topic"] + NODE_HALF_W, topic_pos[tidx][1],
                COL_X["opportunity"] - NODE_HALF_W, oy,
                colors[tidx], topic_fid[tidx], opp_fid[k],
            ))

    # --- three layers of written detail below the diagram ---

    opp_list_items = []
    for k, opp in enumerate(opportunities, start=1):
        opp_list_items.append(
            f'<div class="opp-card"><div class="opp-num">{k}</div>'
            f'<div class="opp-text">{esc(opp["text"])}</div></div>'
        )
    opportunities_summary = spec.get("opportunities_summary", "")
    summary_text_html = f'<p class="summary-text">{esc(opportunities_summary)}</p>' if opportunities_summary else ""

    deepdive_items = []
    for k, opp in enumerate(opportunities, start=1):
        headline = opp_headline(opp)
        body = opp.get("deep_dive") or opp["text"]
        rel = [nm for nm in opp.get("related_topics", []) if nm in name_to_idx]
        tags = "".join(
            f'<span class="tag-pill hue" style="border-color:{colors[name_to_idx[nm]]}66; --hue:{colors[name_to_idx[nm]]}">{esc(nm)}</span>'
            for nm in rel
        )
        deepdive_items.append(f'''
        <div class="deepdive-card">
          <div class="deepdive-head"><span class="deepdive-num">{k}</span><span class="deepdive-title">{esc(headline)}</span></div>
          {f'<div class="deepdive-tags">{tags}</div>' if tags else ""}
          <p class="deepdive-text">{esc(body)}</p>
        </div>''')

    def detail_rows(icon, items, color):
        if not items:
            return '<li class="detail-row-empty">None captured</li>'
        rows = []
        for it in items:
            text = esc(it["text"]) + cite_marker(it.get("source_url"))
            rows.append(f'<li><span class="row-icon hue" style="--hue:{color}">{icon}</span>{text}</li>')
        return "".join(rows)

    topic_detail_items = []
    for i, t in enumerate(topics):
        narrative = t.get("narrative", "")
        topic_detail_items.append(f'''
        <div class="detail-card" style="border-left-color:{colors[i]};">
          <h3 class="hue" style="--hue:{colors[i]}">{esc(t["name"])}</h3>
          {f'<p class="detail-narrative">{esc(narrative)}</p>' if narrative else ""}
          <div class="detail-columns">
            <div><h4>Trends</h4><ul class="detail-list">{detail_rows("↗", t.get("trends") or [], colors[i])}</ul></div>
            <div><h4>Innovations</h4><ul class="detail-list">{detail_rows("✦", t.get("innovations") or [], colors[i])}</ul></div>
          </div>
        </div>''')

    overlap_detail_items = []
    for ov in overlaps:
        narrative = ov.get("narrative", "")
        overlap_detail_items.append(f'''
        <div class="detail-card" style="border-left-color:{INK};">
          <h3>{esc(" × ".join(ov["topics"]))}</h3>
          {f'<p class="detail-narrative">{esc(narrative)}</p>' if narrative else ""}
          <ul class="detail-list">{detail_rows("⬥", ov.get("items") or [], NEUTRAL)}</ul>
        </div>''')

    citations_section_html = house_sources(
        [(url, "") for url in citation_order],
        "Every source cited above, numbered in order of first appearance. PM-supplied items aren't listed, only claims sourced from the web.")
    note_html = house_note("Convergence Map", "1.10",
        "↗ trend &middot; ✦ innovation &middot; ⬥ shared or overlap item &middot; <sup>[N]</sup> links to Sources &middot; numbered badges match the opportunity list")

    title = esc(spec.get("title", "Convergence Map"))
    subtitle = esc(spec.get("subtitle", "Innovation opportunities at the overlaps"))
    kicker = esc(spec.get("kicker", "CONVERGENCE MAP · METHOD 1.10"))

    legend_chips = "".join(
        f'<span class="legend-chip hue" style="border-color:{colors[i]}66; background:{colors[i]}1f; --hue:{colors[i]}">{esc(t["name"])}</span>'
        for i, t in enumerate(topics)
    )

    opp_list_html = "".join(opp_list_items) if opp_list_items else '<div class="opp-card"><div class="opp-text">No opportunities captured yet.</div></div>'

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
  <div class="hint">Topics flow into overlaps, overlaps flow into opportunities. Click any node to trace its connections and dim the rest; click elsewhere or press Esc to reset.</div>
  <div class="legend">{legend_chips}</div>
  <div class="diagram-wrap" id="diagram-wrap">
    <svg viewBox="0 0 {VB_W} {vb_h}" xmlns="http://www.w3.org/2000/svg">
      {''.join(flows)}
    </svg>
    {''.join(overlay_html)}
  </div>
  <div class="section">
    <h2>Innovation opportunities</h2>
    {summary_text_html}
    <div class="opp-grid">{opp_list_html}</div>
  </div>

  <div class="section">
    <h2>Opportunity deep dives</h2>
    <div class="deepdive-list">{''.join(deepdive_items) if deepdive_items else '<p class="summary-text">No opportunities captured yet.</p>'}</div>
  </div>

  <div class="section">
    <h2>The map in detail</h2>
    <div class="section-sub">Every trend, innovation, and shared item researched for this map — nothing is truncated here, even where the diagram above only shows a highlight reel.</div>
    <div class="detail-list-topics">{''.join(topic_detail_items)}</div>
    {f'<div class="detail-list-overlaps">{"".join(overlap_detail_items)}</div>' if overlap_detail_items else ""}
  </div>
  {citations_section_html}

  {note_html}

<script>
(function () {{
  var items = Array.prototype.slice.call(document.querySelectorAll('.focusable'));
  var flows = Array.prototype.slice.call(document.querySelectorAll('.flow'));
  var wrap = document.getElementById('diagram-wrap');

  function clearFocus() {{
    items.forEach(function (el) {{ el.classList.remove('is-active', 'is-dimmed'); }});
    flows.forEach(function (p) {{ p.classList.remove('flow-active', 'flow-dim'); }});
  }}

  function setFocus(target) {{
    var wasActive = target.classList.contains('is-active');
    clearFocus();
    if (wasActive) return;
    var id = target.getAttribute('data-focus-id');
    items.forEach(function (el) {{
      if (el === target) el.classList.add('is-active');
      else el.classList.add('is-dimmed');
    }});
    flows.forEach(function (p) {{
      if (p.getAttribute('data-from') === id || p.getAttribute('data-to') === id) p.classList.add('flow-active');
      else p.classList.add('flow-dim');
    }});
  }}

  items.forEach(function (el) {{
    el.addEventListener('click', function (e) {{
      e.stopPropagation();
      setFocus(el);
    }});
  }});

  wrap.addEventListener('click', clearFocus);
  document.addEventListener('keydown', function (e) {{
    if (e.key === 'Escape') clearFocus();
  }});
}})();
</script>
{HOUSE_THEME_JS}
</body>
</html>"""

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(page)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python render_convergence_map.py <spec.json> <output.html>")
        sys.exit(1)
    spec_data = load_spec(sys.argv[1])
    render(spec_data, sys.argv[2])
    print(f"Wrote {sys.argv[2]}")
