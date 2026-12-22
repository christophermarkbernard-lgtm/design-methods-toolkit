#!/usr/bin/env python3
"""Render an Initial Opportunity Map (Kumar, 101 Design Methods, 1.12) as one
self-contained HTML page in the toolkit house style shared by all five renderers: a 2x2 defined by two dimensions, industry participants
as bubbles, candidate opportunity spaces as dashed regions, optional trend
arrows. Usage: python render_opportunity_map.py spec.json output.html"""
import json, sys, html, re, textwrap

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


PALETTE = HOUSE_SERIES  # shared data hues, same order on every page
INK, MUTED, ACCENT = "var(--ink)", "var(--muted)", HOUSE_HUES["coral"]
_ORG, _PERSON, _OFFER, _SERVICE = HOUSE_HUES["blue"], HOUSE_HUES["green"], HOUSE_HUES["amber"], HOUSE_HUES["violet"]
CATEGORY_COLORS = {
    "organization": _ORG, "org": _ORG, "company": _ORG,
    "person": _PERSON, "practitioner": _PERSON, "people": _PERSON,
    "offering": _OFFER, "product": _OFFER, "service": _SERVICE,
}
CATEGORY_LABEL = {
    "organization": "Organization", "org": "Organization", "company": "Organization",
    "person": "Practitioner", "practitioner": "Practitioner", "people": "Practitioner",
    "offering": "Offering", "product": "Offering", "service": "Service",
}
SIZE_R = {"sm": 8, "md": 12, "lg": 17}
_COLOR_RE = re.compile(r'^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$|^(?:rgb|rgba|hsl|hsla)\([0-9.,%\s]+\)$')

VIZ_CSS = """
/* Initial Opportunity Map visualization: the 2x2 plot, participant bubbles, opportunity spaces */
.map-wrap{max-width:900px;margin:0 auto}
.map-wrap svg{width:100%;height:auto;display:block}
.plot-rect{fill:var(--wash);stroke:var(--border)}
.grid-line{stroke:var(--grid-ink)}
.axis-line{stroke:var(--ink)}
#axis path{stroke:var(--ink)}
#arrow path{fill:var(--muted)}
.trend-arrow{stroke:var(--muted)}
.axis-end{fill:var(--ink);font-size:15px;font-weight:700}
.dim-name{fill:var(--muted);font-size:12px;font-weight:700;letter-spacing:0.08em;text-transform:uppercase}
.participant circle{stroke:var(--halo)}
.part-label{fill:var(--body-text);font-size:12.5px;font-weight:600;paint-order:stroke;stroke:var(--halo);stroke-width:3px}
.space-region{fill:var(--accent);stroke:var(--accent)}
.space-badge{fill:var(--accent)}
.space-label{fill:var(--accent-ink);font-size:12.5px;font-weight:700;paint-order:stroke;stroke:var(--halo);stroke-width:3px}
.space-badge-num{fill:var(--on-accent);font-size:14px;font-weight:800}
.trend-label{fill:var(--muted);font-size:11px;font-style:italic;paint-order:stroke;stroke:var(--halo);stroke-width:3px}
.focusable{cursor:pointer;transition:opacity .2s ease}
.focusable.is-dimmed{opacity:var(--dim-opacity)}
.focusable.is-active circle{filter:drop-shadow(0 0 8px var(--focus-glow))}
.dim-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.dim-card{background:var(--card-bg);border:1px solid var(--border);border-radius:14px;padding:18px 20px}
.dim-axis{font-size:12px;font-weight:800;letter-spacing:0.05em;color:var(--accent-text);text-transform:uppercase;margin-bottom:8px}
.dim-poles{display:flex;align-items:center;gap:8px;font-size:15px;font-weight:700;margin-bottom:10px}
.dim-arrow{color:var(--muted)}
.dim-narr{font-size:13.5px;line-height:1.6;color:var(--body-text-2);margin:0}
.part-table{width:100%;border-collapse:collapse;font-size:13.5px}
.part-table th{text-align:left;font-size:11px;text-transform:uppercase;letter-spacing:0.06em;color:var(--muted);font-weight:700;padding:0 12px 10px;border-bottom:1px solid var(--border-2)}
.part-table td{padding:10px 12px;border-bottom:1px solid var(--border-soft);color:var(--body-text);vertical-align:top}
.part-table td a{color:inherit;text-decoration:underline dotted}
.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:8px;vertical-align:middle}
.muted-cell{color:var(--muted)}
@media (max-width:640px){.dim-grid{grid-template-columns:1fr}}
@media print{.focusable.is-dimmed{opacity:1 !important}}
"""

VB_W, VB_H, PAD = 900, 760, 96
PLOT_X0, PLOT_Y0 = PAD, PAD
PLOT_W, PLOT_H = VB_W - 2 * PAD, VB_H - 2 * PAD
PLOT_X1, PLOT_Y1 = PLOT_X0 + PLOT_W, PLOT_Y0 + PLOT_H
CX, CY = PLOT_X0 + PLOT_W / 2, PLOT_Y0 + PLOT_H / 2

def safe_color(v, fb):
    return v.strip() if isinstance(v, str) and _COLOR_RE.match(v.strip()) else fb

def esc(s):
    return html.escape(str(s))

def clamp01(v):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return 0.5
    return max(0.0, min(1.0, v))

def to_px(x, y):
    return (PLOT_X0 + clamp01(x) * PLOT_W, PLOT_Y0 + (1 - clamp01(y)) * PLOT_H)

def side_label(text, x, anchor):
    """Wrap a left/right axis label. Returns its SVG and an estimate of its width in px."""
    lines = textwrap.wrap(str(text), 14, break_long_words=False) or [""]
    top = CY - (len(lines) - 1) * 9
    spans = "".join(f'<tspan x="{x}" y="{top + i * 18:.1f}">{esc(line)}</tspan>' for i, line in enumerate(lines))
    svg = f'<text x="{x}" y="{CY:.1f}" class="axis-end" text-anchor="{anchor}" dominant-baseline="middle">{spans}</text>'
    return svg, max(map(len, lines)) * 10

def category_color(cat):
    return CATEGORY_COLORS.get(str(cat).strip().lower(), _ORG) if cat else _ORG

def render(spec, out_path):
    dims = spec.get("dimensions", {})
    xd, yd = dims.get("x", {}), dims.get("y", {})
    x_low, x_high, x_label = esc(xd.get("low", "Low")), esc(xd.get("high", "High")), esc(xd.get("label", "Key dimension 1"))
    y_low, y_high, y_label = esc(yd.get("low", "Low")), esc(yd.get("high", "High")), esc(yd.get("label", "Key dimension 2"))
    participants = spec.get("participants", [])
    trends = spec.get("trends", [])
    spaces = spec.get("opportunity_spaces", [])

    citation_order, citation_index = [], {}

    def cite(url):
        # Only http(s) links become citations, so a javascript: or data: URL in a
        # spec can never turn into a clickable link on the page.
        url = url.strip() if isinstance(url, str) else ""
        if not re.match(r'^https?://', url, re.I):
            return ""
        if not url:
            return ""
        if url not in citation_index:
            citation_index[url] = len(citation_order) + 1
            citation_order.append(url)
        n = citation_index[url]
        return f'<sup class="cite"><a href="#cite-{n}">[{n}]</a></sup>'

    sp_svg = []
    sp_svg.append(f'<rect class="plot-rect" x="{PLOT_X0}" y="{PLOT_Y0}" width="{PLOT_W}" height="{PLOT_H}" rx="14" fill="rgba(255,255,255,0.02)" stroke="var(--border)"/>')
    for q in (0.25, 0.5, 0.75):
        gx, gy = PLOT_X0 + q * PLOT_W, PLOT_Y0 + q * PLOT_H
        op = "0.10" if q == 0.5 else "0.05"
        sp_svg.append(f'<line class="grid-line" x1="{gx:.1f}" y1="{PLOT_Y0}" x2="{gx:.1f}" y2="{PLOT_Y1}" stroke="white" stroke-opacity="{op}"/>')
        sp_svg.append(f'<line class="grid-line" x1="{PLOT_X0}" y1="{gy:.1f}" x2="{PLOT_X1}" y2="{gy:.1f}" stroke="white" stroke-opacity="{op}"/>')

    for i, sp in enumerate(spaces, start=1):
        sid = f"space-{i}"
        scx, scy = to_px(sp.get("x", 0.5), sp.get("y", 0.5))
        r = max(28, clamp01(sp.get("radius", 0.16)) * (min(PLOT_W, PLOT_H) / 2))
        label = esc(sp.get("label", sp.get("headline", f"Opportunity {i}")))
        sp_svg.append(
            f'<g class="space focusable" data-focus="{sid}">'
            f'<circle class="space-region" cx="{scx:.1f}" cy="{scy:.1f}" r="{r:.1f}" fill="{ACCENT}" fill-opacity="0.10" stroke="{ACCENT}" stroke-opacity="0.7" stroke-width="1.6" stroke-dasharray="6 5"/>'
            f'<circle class="space-badge" cx="{scx:.1f}" cy="{(scy - r + 2):.1f}" r="13" fill="{ACCENT}"/>'
            f'<text x="{scx:.1f}" y="{(scy - r + 2):.1f}" text-anchor="middle" dominant-baseline="central" class="space-badge-num">{i}</text>'
            f'<text x="{scx:.1f}" y="{(scy + 5):.1f}" text-anchor="middle" class="space-label">{label}</text></g>'
        )

    for tr in trends:
        frm, to = tr.get("from"), tr.get("to")
        if not (isinstance(frm, (list, tuple)) and isinstance(to, (list, tuple))):
            continue
        x1, y1 = to_px(frm[0], frm[1])
        x2, y2 = to_px(to[0], to[1])
        mx = (x1 + x2) / 2 + (y2 - y1) * 0.18
        my = (y1 + y2) / 2 - (x2 - x1) * 0.18
        sp_svg.append(f'<path class="trend-arrow" d="M{x1:.1f},{y1:.1f} Q{mx:.1f},{my:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="#9CA3AF" stroke-width="2" stroke-opacity="0.55" marker-end="url(#arrow)"/>')
        if tr.get("text"):
            sp_svg.append(f'<text x="{mx:.1f}" y="{my:.1f}" class="trend-label" text-anchor="middle">{esc(tr["text"])}</text>')

    sp_svg.append(f'<line class="axis-line" x1="{PLOT_X0-14}" y1="{CY:.1f}" x2="{PLOT_X1+14}" y2="{CY:.1f}" stroke="{INK}" stroke-width="2" marker-start="url(#axis)" marker-end="url(#axis)"/>')
    sp_svg.append(f'<line class="axis-line" x1="{CX:.1f}" y1="{PLOT_Y1+14}" x2="{CX:.1f}" y2="{PLOT_Y0-14}" stroke="{INK}" stroke-width="2" marker-start="url(#axis)" marker-end="url(#axis)"/>')
    low_svg, low_w = side_label(xd.get("low", "Low"), PLOT_X0 - 28, "end")
    high_svg, high_w = side_label(xd.get("high", "High"), PLOT_X1 + 28, "start")
    sp_svg += [low_svg, high_svg]
    # Widen both sides equally when a label needs more room than PAD leaves:
    # 28px for the arrow, the label itself, then 40px for the vertical axis title.
    extra = max(0, 28 + max(low_w, high_w) + 40 - PAD)
    view_x, view_w = -extra, VB_W + 2 * extra
    sp_svg.append(f'<text x="{CX:.1f}" y="{PLOT_Y0-24}" class="axis-end" text-anchor="middle">{y_high}</text>')
    sp_svg.append(f'<text x="{CX:.1f}" y="{PLOT_Y1+38}" class="axis-end" text-anchor="middle">{y_low}</text>')

    for j, p in enumerate(participants, start=1):
        pid = f"part-{j}"
        pcx, pcy = to_px(p.get("x", 0.5), p.get("y", 0.5))
        r = SIZE_R.get(str(p.get("size", "md")).lower(), SIZE_R["md"])
        color = safe_color(p.get("color"), category_color(p.get("category")))
        name = esc(p.get("name", f"Participant {j}"))
        flip = pcx > PLOT_X0 + PLOT_W * 0.78
        lx = pcx - r - 6 if flip else pcx + r + 6
        anchor = "end" if flip else "start"
        sp_svg.append(
            f'<g class="participant focusable" data-focus="{pid}">'
            f'<circle cx="{pcx:.1f}" cy="{pcy:.1f}" r="{r}" fill="{color}" fill-opacity="0.9" stroke="#0B0D12" stroke-width="1.5"/>'
            f'<text x="{lx:.1f}" y="{pcy:.1f}" class="part-label" text-anchor="{anchor}" dominant-baseline="middle">{name}</text></g>'
        )

    dim_labels = (
        f'<text x="{CX:.1f}" y="{VB_H-14}" class="dim-name" text-anchor="middle">{x_label}</text>'
        f'<text x="{view_x + 20}" y="{CY:.1f}" class="dim-name" text-anchor="middle" transform="rotate(-90 {view_x + 20} {CY:.1f})">{y_label}</text>'
    )

    def quadrant(o):
        x, y = clamp01(o.get("x", 0.5)), clamp01(o.get("y", 0.5))
        return f"{y_high if y >= 0.5 else y_low} / {x_high if x >= 0.5 else x_low}"

    xn, yn = xd.get("narrative", ""), yd.get("narrative", "")
    # Built outside the f-strings so this parses on Python 3.8+, not only 3.12+.
    xn_html = f'<p class="dim-narr">{esc(xn)}</p>' if xn else ""
    yn_html = f'<p class="dim-narr">{esc(yn)}</p>' if yn else ""
    dims_html = (
        f'<div class="dim-card"><div class="dim-axis">X · {x_label}</div>'
        f'<div class="dim-poles"><span>{x_low}</span><span class="dim-arrow">&harr;</span><span>{x_high}</span></div>'
        f'{xn_html}</div>'
        f'<div class="dim-card"><div class="dim-axis">Y · {y_label}</div>'
        f'<div class="dim-poles"><span>{y_low}</span><span class="dim-arrow">&harr;</span><span>{y_high}</span></div>'
        f'{yn_html}</div>'
    )

    summary = spec.get("opportunities_summary", "")
    summary_html = f'<p class="summary-text">{esc(summary)}</p>' if summary else ""
    # Opportunity sections render above the participant table, so number their
    # citations first to keep [N] in first-appearance order on the page.
    cards, deep = [], []
    for i, sp in enumerate(spaces, start=1):
        headline = esc(sp.get("headline", sp.get("label", f"Opportunity space {i}")))
        marker = cite(sp.get("source_url"))
        cards.append(f'<div class="opp-card"><div class="opp-num">{i}</div><div class="opp-head">{headline}</div><div class="opp-text">{esc(sp.get("text", ""))}{marker}</div></div>')
        body = esc(sp.get("deep_dive") or sp.get("text") or "")
        q = quadrant(sp) if isinstance(sp.get("x"), (int, float)) else ""
        quad_html = f'<span class="quad-pill">{q}</span>' if q else ""
        deep.append(f'<div class="deepdive-card"><div class="deepdive-head"><span class="deepdive-num">{i}</span><span class="deepdive-title">{headline}</span>{quad_html}</div><p class="deepdive-text">{body}{marker}</p></div>')
    cards_html = "".join(cards) or '<div class="opp-card"><div class="opp-text">No opportunity spaces identified yet.</div></div>'
    deep_html = "".join(deep) or '<p class="summary-text">No opportunity spaces identified yet.</p>'

    rows = []
    for p in participants:
        color = safe_color(p.get("color"), category_color(p.get("category")))
        cat = CATEGORY_LABEL.get(str(p.get("category", "")).strip().lower(), esc(p.get("category", "") or "—"))
        note = esc(p.get("note", "")) + cite(p.get("source_url"))
        rows.append(f'<tr><td><span class="dot" style="background:{color}"></span>{esc(p.get("name", ""))}</td><td class="muted-cell">{cat}</td><td class="muted-cell">{quadrant(p)}</td><td>{note}</td></tr>')
    part_table = '<table class="part-table"><thead><tr><th>Participant</th><th>Type</th><th>Quadrant (Y / X)</th><th>Note</th></tr></thead><tbody>' + ("".join(rows) or '<tr><td colspan="4" class="muted-cell">None plotted.</td></tr>') + '</tbody></table>'

    citations = house_sources([(u, "") for u in citation_order],
                              "Every source cited above, numbered in order of first appearance. PM-supplied items aren't listed.")
    note_html = house_note("Initial Opportunity Map", "1.12",
        "2&times;2 defined by two key dimensions &middot; bubbles are participants &middot; dashed regions are opportunity spaces &middot; <sup>[N]</sup> links to Sources")

    title = esc(spec.get("title", "Initial Opportunity Map"))
    subtitle = esc(spec.get("subtitle", "Where to play: participants, white space, and opportunity"))
    kicker = esc(spec.get("kicker", "INITIAL OPPORTUNITY MAP · METHOD 1.12"))
    legend = "".join(
        f'<span class="legend-chip hue" style="border-color:{c}66;background:{c}1f;--hue:{c}">{label}</span>'
        for label, c in (("Organization", _ORG), ("Practitioner", _PERSON), ("Offering", _OFFER),
                         ("Service", _SERVICE), ("Opportunity space", ACCENT)))

    page = f"""<!DOCTYPE html>
<html lang="en"><head>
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
  <div class="hint">Bubbles are industry participants; dashed regions are candidate opportunity spaces. Click any bubble or space to isolate it; click empty space or press Esc to reset.</div>
  <div class="legend">{legend}</div>
  <div class="map-wrap" id="map-wrap" style="max-width:{view_w}px">
    <svg viewBox="{view_x} 0 {view_w} {VB_H}" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <marker id="arrow" markerWidth="9" markerHeight="9" refX="6" refY="3" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L6,3 L0,6 Z" fill="#9CA3AF"/></marker>
        <marker id="axis" markerWidth="10" markerHeight="10" refX="5" refY="4" orient="auto-start-reverse" markerUnits="strokeWidth"><path d="M0,0 L8,4 L0,8" fill="none" stroke="{INK}" stroke-width="1.4"/></marker>
      </defs>
      {''.join(sp_svg)}
      {dim_labels}
    </svg>
  </div>
  <div class="section"><h2>Innovation opportunities</h2>{summary_html}<div class="opp-grid">{cards_html}</div></div>
  <div class="section"><h2>Opportunity space deep dives</h2><div class="deepdive-list">{deep_html}</div></div>
  <div class="section"><h2>The two key dimensions</h2><div class="section-sub">Two strategically significant dimensions, prompted by the trends shaping this industry, define where to play.</div><div class="dim-grid">{dims_html}</div></div>
  <div class="section"><h2>Industry participants</h2><div class="section-sub">Everyone plotted on the map, with the quadrant they fall in. Empty quadrants and thin regions are what the opportunity spaces build on.</div>{part_table}</div>
  {citations}
  {note_html}
<script>
(function () {{
  var items = Array.prototype.slice.call(document.querySelectorAll('.focusable'));
  var wrap = document.getElementById('map-wrap');
  function clear() {{ items.forEach(function (el) {{ el.classList.remove('is-active','is-dimmed'); }}); }}
  function focus(t) {{ var was = t.classList.contains('is-active'); clear(); if (was) return; items.forEach(function (el) {{ el.classList.add(el === t ? 'is-active' : 'is-dimmed'); }}); }}
  items.forEach(function (el) {{ el.addEventListener('click', function (e) {{ e.stopPropagation(); focus(el); }}); }});
  wrap.addEventListener('click', clear);
  document.addEventListener('keydown', function (e) {{ if (e.key === 'Escape') clear(); }});
}})();
</script>
{HOUSE_THEME_JS}
</body></html>"""
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(page)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python render_opportunity_map.py <spec.json> <output.html>")
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as f:
        render(json.load(f), sys.argv[2])
    print(f"Wrote {sys.argv[2]}")
