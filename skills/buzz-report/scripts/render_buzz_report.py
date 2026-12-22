#!/usr/bin/env python3
"""
Render a Buzz Report (Vijay Kumar, 101 Design Methods, method 1.1) from its
Markdown into one self-contained HTML page in the toolkit house style shared by
all five renderers.

The Markdown report is the canonical copy, so this renderer reads it directly
instead of a separate spec, which means the HTML can't drift from the .md. It
understands the report template (title line, Driving question, Scan frame,
Signals with What / Source / Domain / Verdict, Synthesis, For next cycle,
Sources) and renders any other section as plain prose, so older or hand-edited
reports still come through.

Usage:
    python render_buzz_report.py report.md report.html

Problems worth fixing in the report (a signal with no URL, a signal URL missing
from Sources, no outside-domain signals) are printed to stderr as warnings.
"""
import html
import re
import sys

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

VIZ_CSS = """
/* Buzz Report visualization: scan profile, signal cards, synthesis blocks */
.profile{max-width:900px;margin:0 auto;background:var(--card-bg);border:1px solid var(--border);border-radius:14px;padding:8px 20px}
.profile-row{display:grid;grid-template-columns:150px 1fr minmax(170px,auto);gap:14px;align-items:center;padding:10px 0}
.profile-row+.profile-row{border-top:1px solid var(--border-soft)}
.profile-label{font-size:12.5px;font-weight:700;color:var(--muted)}
.bar{display:flex;gap:2px;height:12px;border-radius:999px;overflow:hidden;background:var(--field-bg)}
.bar>span{display:block;height:100%;background:var(--hue)}
.profile-counts{display:flex;gap:4px 12px;flex-wrap:wrap;font-size:12px;color:var(--body-text-2)}
.swatch{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:5px;vertical-align:middle;background:var(--hue)}
.signal-list{display:flex;flex-direction:column;gap:12px}
.signal{background:var(--card-bg);border:1px solid var(--border);border-radius:14px;padding:16px 20px}
.signal.is-outside{border-left:3px solid var(--outside)}
.signal-top{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-bottom:10px}
.signal-title{margin:0 0 6px;font-size:16px;line-height:1.35;font-weight:800;color:var(--ink)}
.signal-what{margin:0 0 10px;font-size:14px;line-height:1.6;color:var(--body-text)}
.signal-verdict{margin:0 0 10px;padding:10px 12px;border-radius:10px;background:var(--wash);border:1px solid var(--border-soft);font-size:13.5px;line-height:1.55;color:var(--body-text)}
.verdict-label{display:block;font-size:11.5px;font-weight:800;color:var(--accent-text);margin-bottom:3px}
.signal-src{font-size:12px;line-height:1.5;color:var(--muted)}
.signal-extra{margin-top:8px}
.synth-grid,.road-grid,.next-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.synth-block{margin-top:16px}
.card.edge-tension{border-left:3px solid var(--tension)}
.ledger{list-style:none;margin:0;padding:0}
.ledger li{display:grid;grid-template-columns:100px 1fr;gap:12px;align-items:baseline;padding:10px 0;border-bottom:1px solid var(--border-soft)}
.ledger li:last-child{border-bottom:0}
.ledger-text{font-size:14px;line-height:1.55;color:var(--body-text)}
.ledger-why{display:block;font-size:13px;line-height:1.5;color:var(--body-text-2);margin-top:2px}
.ledger .tag{justify-self:start}
.road{background:var(--card-bg);border:1px solid var(--border);border-top:3px solid;border-radius:14px;padding:16px 20px}
.road h3{margin:0 0 10px;font-size:14px;font-weight:800}
.flow-gap>*+*{margin-top:10px}
.prose a,.detail-list a{color:var(--link)}
code{font:12.5px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:var(--field-bg);padding:1px 5px;border-radius:4px}
:root{--outside:#A78BFA;--tension:#F2B84B}
@media (max-width:720px){.profile-row{grid-template-columns:1fr;gap:6px} .synth-grid,.road-grid,.next-grid{grid-template-columns:1fr} .ledger li{grid-template-columns:1fr;gap:4px}}
@media print{.signal,.card,.road{break-inside:avoid}}
"""

_URL_RE = re.compile(r"https?://[^\s<>()\[\]]+")
_TRAIL = ".,;:!?'\""
OUTSIDE_HUE, CORE_HUE = HOUSE_HUES["violet"], HOUSE_HUES["blue"]
RELEVANCE = [  # label, strength pill class, bar hue
    ("High", "sig-strong", HOUSE_HUES["coral"]),
    ("Medium", "sig-moderate", HOUSE_HUES["amber"]),
    ("Low", "sig-weak", HOUSE_HUES["gray"]),
]
STATUS_HUE = {"supported": HOUSE_HUES["green"], "falsified": HOUSE_HUES["coral"], "open": HOUSE_HUES["gray"]}
STATUS_ALIAS = {"confirmed": "supported", "rejected": "falsified"}


def warn(msg):
    print(f"warning: {msg}", file=sys.stderr)


def esc(s):
    return html.escape(str(s), quote=True)


def inline(text):
    """Escape text, then apply a small Markdown subset: links, bare URLs, code,
    bold, italic. Links and code are set aside before escaping so their contents
    are escaped exactly once, and only http(s) URLs ever become hrefs."""
    tokens = []

    def stash(fragment):
        tokens.append(fragment)
        return f"\x00{len(tokens) - 1}\x00"

    def md_link(m):
        url = house_safe_url(m.group(2))
        if not url:
            return m.group(1)
        return stash(f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(m.group(1))}</a>')

    def bare(m):
        url, trail = m.group(0), ""
        while url and url[-1] in _TRAIL:
            url, trail = url[:-1], url[-1] + trail
        return stash(f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(url)}</a>') + trail

    t = re.sub(r"\[([^\]]+)\]\((\S+?)\)", md_link, text)
    t = re.sub(r"`([^`]+)`", lambda m: stash(f"<code>{esc(m.group(1))}</code>"), t)
    t = _URL_RE.sub(bare, t)
    t = esc(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    return re.sub(r"\x00(\d+)\x00", lambda m: tokens[int(m.group(1))], t)


def blocks(lines):
    """Generic Markdown blocks: paragraphs and (flattened) lists."""
    out, para, items, kind = [], [], [], None

    def flush():
        nonlocal para, items, kind
        if para:
            out.append(f'<p class="prose">{inline(" ".join(para))}</p>')
        if items:
            tag = "ol" if kind == "ol" else "ul"
            out.append(f'<{tag} class="detail-list">' + "".join(f"<li>{inline(i)}</li>" for i in items) + f"</{tag}>")
        para, items, kind = [], [], None

    for line in lines:
        if not line.strip():
            flush()
            continue
        m = re.match(r"^\s*([-*]|\d+[.)])\s+(.*)$", line)
        if m:
            if para:
                out.append(f'<p class="prose">{inline(" ".join(para))}</p>')
                para = []
            k = "ol" if m.group(1)[0].isdigit() else "ul"
            if items and k != kind:
                flush()
            kind = k
            items.append(m.group(2).strip())
        elif items and line.startswith(("  ", "\t")):
            items[-1] += " " + line.strip()
        else:
            if items:
                flush()
            para.append(line.strip())
    flush()
    return '<div class="flow-gap">' + "".join(out) + "</div>" if out else ""


def parse(md):
    doc = {"title": "", "meta": [], "sections": []}
    current = None
    for line in md.replace("\r\n", "\n").split("\n"):
        if line.startswith("# ") and not doc["title"] and current is None:
            doc["title"] = line[2:].strip()
        elif line.startswith("## "):
            current = [line[3:].strip(), []]
            doc["sections"].append(current)
        elif current is None:
            doc["meta"].append(line)
        else:
            current[1].append(line)
    return doc


def labeled(line):
    """'**Label:** value' at the start of a line (optionally a list item) -> (label, value)."""
    m = re.match(r"^\s*(?:[-*]\s+)?\*\*([^*]+?)\*\*:?\s*(.*)$", line)
    if not m:
        return None
    return m.group(1).strip().rstrip(":").strip(), m.group(2).strip()


def split_url(text):
    m = _URL_RE.search(text)
    if not m:
        return "", text.strip()
    url = m.group(0).rstrip(_TRAIL)
    label = (text[:m.start()] + text[m.end():])
    label = re.sub(r"\*?\(weakly sourced\)\*?", "", label, flags=re.I)
    label = re.sub(r"[\s\u2014\u2013\-:,]+$", "", label.strip())
    return url, label.strip()


def parse_signals(lines):
    signals, intro, cur, field = [], [], None, None
    for line in lines:
        if line.startswith("### "):
            cur = {"headline": line[4:].strip(), "fields": {}, "extra": []}
            signals.append(cur)
            field = None
            continue
        if cur is None:
            intro.append(line)
            continue
        lab = labeled(line) if re.match(r"^\s*[-*]\s+\*\*", line) else None
        if lab:
            field = lab[0].lower()
            cur["fields"][field] = lab[1]
        elif line.strip() and field and line.startswith(("  ", "\t")):
            cur["fields"][field] += " " + line.strip()
        elif line.strip():
            field = None
            cur["extra"].append(line)
    return intro, signals


def relevance_of(verdict):
    m = (re.search(r"\b(high|medium|moderate|low)(?:\s+|-)relevance\b", verdict, re.I)
         or re.search(r"\brelevance\s*[:\-]?\s*(high|medium|moderate|low)\b", verdict, re.I))
    if not m:
        return None
    word = m.group(1).lower()
    return "Medium" if word in ("medium", "moderate") else word.capitalize()


def parse_labeled_blocks(lines):
    """Split a section into blocks that start with a bold label line."""
    blocks_, cur = [], None
    for line in lines:
        lab = labeled(line) if re.match(r"^\*\*", line) else None
        if lab:
            cur = [lab[0], [lab[1]] if lab[1] else []]
            blocks_.append(cur)
        elif cur is None:
            if line.strip():
                cur = ["", [line]]
                blocks_.append(cur)
        else:
            cur[1].append(line)
    return blocks_


def list_items(lines):
    items = []
    for line in lines:
        m = re.match(r"^(\s*)[-*]\s+(.*)$", line)
        if m:
            items.append([len(m.group(1).expandtabs(4)), m.group(2).strip()])
        elif items and line.strip():
            items[-1][1] += " " + line.strip()
    return items


def parse_ledger(lines):
    rows = []
    for _, text in list_items(lines):
        parts = re.split(r"\s*(?:\u2192|->)\s*", text, maxsplit=1)
        assumption = parts[0].strip()
        rest = parts[1] if len(parts) > 1 else ""
        m = re.match(r"\W*(partially supported|partly supported|supported|falsified|open|confirmed|rejected|inverted)\b"
                     r"[\s*]*[\u2014\u2013:\-]?\s*(.*)$", rest, re.I)
        status, why = (m.group(1).lower(), m.group(2).strip()) if m else ("", rest.strip())
        rows.append({"assumption": assumption, "status": STATUS_ALIAS.get(status, status), "raw": status, "why": why})
    return rows


def parse_roadmap(lines):
    groups = {"act": [], "watch": [], "other": []}
    current = "other"
    for indent, text in list_items(lines):
        m = re.match(r"^(act now|watch)\s*:\s*(.*)$", text, re.I)
        if m and indent < 2:
            current = "act" if m.group(1).lower().startswith("act") else "watch"
            if m.group(2):
                groups[current].append(m.group(2))
        else:
            groups[current].append(text)
    return groups


def bar(segments, label):
    total = sum(n for _, n, _ in segments) or 1
    spans = "".join(
        f'<span style="width:{100.0 * n / total:.2f}%;--hue:{hue}"></span>' for _, n, hue in segments if n)
    counts = "".join(
        f'<span><span class="swatch" style="--hue:{hue}"></span>{esc(name)} {n}</span>' for name, n, hue in segments if n)
    return (f'<div class="bar" role="img" aria-label="{esc(label)}">{spans}</div>'
            f'<div class="profile-counts">{counts}</div>')


def render(md, out_path):
    doc = parse(md)
    title_parts = [p.strip() for p in re.split(r"\s+[\u2014\u2013-]\s+", doc["title"]) if p.strip()]
    if title_parts and title_parts[0].lower().startswith("buzz report"):
        title_parts = title_parts[1:]
    product = title_parts[0] if title_parts else (doc["title"] or "Buzz Report")
    tail = " ".join(title_parts[1:])
    date = re.search(r"\d{4}-\d{2}-\d{2}", tail)
    cycle = re.search(r"cycle\s*(\d+)", tail, re.I)
    sub_bits = [f"Cycle {cycle.group(1)}" if cycle else "", date.group(0) if date else ""]
    subtitle = " &middot; ".join(esc(b) for b in sub_bits if b)

    meta, meta_rest = {}, []
    for line in doc["meta"]:
        lab = labeled(line)
        if lab:
            meta[lab[0].lower()] = lab[1]
        elif line.strip():
            meta_rest.append(line)
    if "driving question" not in meta:
        warn("no **Driving question:** line; the report template requires one")

    sections = {}
    order = []
    for name, lines in doc["sections"]:
        key = name.lower()
        for known in ("signals", "synthesis", "for next cycle", "sources"):
            if key.startswith(known):
                key = known
                break
        sections[key] = lines
        order.append((key, name))

    # --- sources first, so signal citations number exactly as the report's list ---
    sources = []
    for line in sections.get("sources", []):
        m = re.match(r"^\s*\d+[.)]\s+(.*)$", line)
        if m:
            url, label = split_url(m.group(1))
            sources.append((url, label))
    index = {u: i for i, (u, _) in enumerate(sources, start=1) if u}

    intro, signals = parse_signals(sections.get("signals", []))
    n_core = n_out = 0
    rel_counts = {"High": 0, "Medium": 0, "Low": 0, "Unrated": 0}
    cards = []
    for sig in signals:
        f = sig["fields"]
        domain = f.get("domain", "")
        om = re.match(r"^\s*outside\b\s*[:\-\u2013\u2014]?\s*(.*)$", domain, re.I)
        outside = bool(om)
        n_out += outside
        n_core += not outside
        rel = relevance_of(f.get("verdict", ""))
        rel_counts[rel or "Unrated"] += 1
        url, src_label = split_url(f.get("source", ""))
        weak = "weakly sourced" in f.get("source", "").lower()
        if not url:
            warn(f"signal {sig['headline'][:50]!r} has no source URL")
        elif url not in index:
            warn(f"signal {sig['headline'][:50]!r} cites a URL missing from ## Sources; appended it")
            sources.append((url, src_label))
            index[url] = len(sources)
        top = []
        if rel:
            pill = next(p for name, p, _ in RELEVANCE if name == rel)
            top.append(f'<span class="sig {pill}">{esc(rel)} relevance</span>')
        if outside:
            name = om.group(1).strip() or "outside domain"
            top.append(f'<span class="tag hue" style="--hue:{OUTSIDE_HUE};border-color:{OUTSIDE_HUE}66">Outside: {esc(name)}</span>')
        else:
            top.append(f'<span class="tag">{esc(domain or "Core-adjacent")}</span>')
        if weak:
            top.append('<span class="basis-tag">weakly sourced</span>')
        cite = f'<sup class="cite"><a href="#cite-{index[url]}">[{index[url]}]</a></sup> ' if url else ""
        known = ("what", "source", "domain", "verdict")
        others = "".join(f'<p class="prose"><strong>{esc(k.capitalize())}:</strong> {inline(v)}</p>'
                         for k, v in f.items() if k not in known)
        extra = blocks(sig["extra"])
        verdict = (f'<div class="signal-verdict"><span class="verdict-label">Verdict</span>{inline(f["verdict"])}</div>'
                   if f.get("verdict") else "")
        what = f'<p class="signal-what">{inline(f["what"])}</p>' if f.get("what") else ""
        src = f'<div class="signal-src">{cite}{inline(src_label)}</div>' if (src_label or cite) else ""
        side = f'<div class="signal-extra">{others}{extra}</div>' if (others or extra) else ""
        cls = "signal is-outside" if outside else "signal"
        cards.append(f'<article class="{cls}"><div class="signal-top">{"".join(top)}</div>'
                     f'<h3 class="signal-title">{inline(sig["headline"])}</h3>{what}{verdict}{side}{src}</article>')
    if signals and n_out == 0:
        warn("no outside-domain signals; the method's floor is two fully outside domains")

    # --- synthesis ---
    ledger_rows, roadmap = [], {"act": [], "watch": [], "other": []}
    synth_html = []
    for label, lines in parse_labeled_blocks(sections.get("synthesis", [])):
        key = label.lower()
        if key.startswith("assumption ledger"):
            ledger_rows = parse_ledger(lines)
            rows = []
            for r in ledger_rows:
                hue = STATUS_HUE.get(r["status"], HOUSE_HUES["gray"])
                status = esc(r["raw"] or "unrated")
                why = f'<span class="ledger-why">{inline(r["why"])}</span>' if r["why"] else ""
                rows.append(f'<li><span class="tag hue" style="--hue:{hue};border-color:{hue}66">{status}</span>'
                            f'<div class="ledger-text">{inline(r["assumption"])}{why}</div></li>')
            synth_html.append(f'<div class="card synth-block"><h3 class="card-title">Assumption ledger</h3>'
                              f'<ul class="ledger">{"".join(rows)}</ul></div>')
        elif key.startswith("roadmap implications"):
            roadmap = parse_roadmap(lines)

            def road(title, items, hue):
                body = ('<ul class="detail-list">' + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>"
                        if items else '<p class="empty">None this cycle.</p>')
                return (f'<div class="road" style="border-top-color:{hue}"><h3 class="hue" style="--hue:{hue}">{title}</h3>{body}</div>')
            extra = blocks(roadmap["other"]) if roadmap["other"] else ""
            synth_html.append('<div class="synth-block"><h3 class="card-title">Roadmap implications</h3>'
                              f'<div class="road-grid">{road("Act now", roadmap["act"], HOUSE_HUES["coral"])}'
                              f'{road("Watch", roadmap["watch"], HOUSE_HUES["blue"])}</div>{extra}</div>')
        else:
            edge = " edge-tension" if key.startswith("signals in tension") else ""
            heading = f'<h3 class="card-title">{esc(label)}</h3>' if label else ""
            synth_html.append(f'<div class="card synth-block{edge}">{heading}{blocks(lines)}</div>')

    # --- scan profile: the report's countable shape, read before the detail ---
    profile_rows = []
    if signals:
        profile_rows.append(("Domain mix", bar([("Core-adjacent", n_core, CORE_HUE), ("Outside", n_out, OUTSIDE_HUE)],
                             f"{n_core} core-adjacent and {n_out} outside-domain signals")))
        profile_rows.append(("Relevance", bar([(n, rel_counts[n], h) for n, _, h in RELEVANCE] +
                             [("Unrated", rel_counts["Unrated"], "var(--border-2)")],
                             ", ".join(f"{rel_counts[k]} {k.lower()}" for k in rel_counts))))
    if ledger_rows:
        tally = {}
        for r in ledger_rows:
            tally[r["status"] or "unrated"] = tally.get(r["status"] or "unrated", 0) + 1
        segs = [(k.capitalize(), tally.get(k, 0), STATUS_HUE[k]) for k in ("supported", "falsified", "open")]
        segs += [(k.capitalize(), n, HOUSE_HUES["gray"]) for k, n in tally.items() if k not in STATUS_HUE]
        profile_rows.append(("Assumptions", bar(segs, ", ".join(f"{n} {k}" for k, n in tally.items()))))
    if roadmap["act"] or roadmap["watch"]:
        profile_rows.append(("Roadmap", bar([("Act now", len(roadmap["act"]), HOUSE_HUES["coral"]),
                                             ("Watch", len(roadmap["watch"]), HOUSE_HUES["blue"])],
                                            f"{len(roadmap['act'])} act now and {len(roadmap['watch'])} watch")))
    profile = ""
    if profile_rows:
        profile = '<div class="profile" aria-label="Scan profile">' + "".join(
            f'<div class="profile-row"><div class="profile-label">{esc(k)}</div>{v}</div>' for k, v in profile_rows) + "</div>"

    # --- assemble sections in the report's own order ---
    body = []
    for key, name in order:
        lines = sections[key]
        if key == "signals":
            sub = f"{len(signals)} signals: {n_core} core-adjacent, {n_out} from outside domains."
            body.append(f'<div class="section"><h2>{esc(name)}</h2><div class="section-sub">{esc(sub)}</div>'
                        f'{blocks(intro)}<div class="signal-list">{"".join(cards)}</div></div>')
        elif key == "synthesis":
            body.append(f'<div class="section"><h2>{esc(name)}</h2>{"".join(synth_html)}</div>')
        elif key == "for next cycle":
            items = []
            for _, text in list_items(lines):
                lab = re.match(r"^([^:]{2,40}):\s*(.*)$", text)
                head, rest = (lab.group(1), lab.group(2)) if lab else ("", text)
                title = f'<h3 class="card-title">{inline(head)}</h3>' if head else ""
                items.append(f'<div class="card">{title}<p class="prose">{inline(rest)}</p></div>')
            inner = f'<div class="next-grid">{"".join(items)}</div>' if items else blocks(lines)
            body.append(f'<div class="section"><h2>{esc(name)}</h2>{inner}</div>')
        elif key == "sources":
            body.append(house_sources(sources, "Every signal's source, numbered as in the report's Sources list."))
        else:
            body.append(f'<div class="section"><h2>{esc(name)}</h2>{blocks(lines)}</div>')
    if "sources" not in sections and sources:
        body.append(house_sources(sources))

    frames = []
    if meta.get("driving question"):
        frames.append(f'<div class="frame"><dt>Driving question</dt><dd>{inline(meta["driving question"])}</dd></div>')
    if meta.get("scan frame"):
        frames.append(f'<div class="frame"><dt>Scan frame</dt><dd>{inline(meta["scan frame"])}</dd></div>')
    for k, v in meta.items():
        if k not in ("driving question", "scan frame"):
            frames.append(f'<div class="frame"><dt>{esc(k.capitalize())}</dt><dd>{inline(v)}</dd></div>')
    framing = f'<dl class="framing">{"".join(frames)}</dl>' if frames else ""
    lead = blocks(meta_rest)
    lead_html = f'<div class="section">{lead}</div>' if lead else ""
    note = house_note("Buzz Report", "1.1",
                      "Outside-domain signals carry a violet edge &middot; <sup>[N]</sup> links to Sources &middot; rendered from the Markdown report")

    page = (
        '<!DOCTYPE html>\n<html lang="en">\n<head>\n' + HOUSE_META + "\n<title>" + esc(product) + " \u00b7 Buzz Report</title>\n"
        + HOUSE_HEAD_JS + "\n<style>\n" + HOUSE_CSS + VIZ_CSS + "</style>\n</head>\n<body>\n" + HOUSE_TOGGLE_HTML + "\n"
        + house_header("BUZZ REPORT \u00b7 METHOD 1.1", product, subtitle) + "\n" + framing + "\n" + profile + "\n"
        + lead_html + "".join(body) + "\n" + note + "\n" + HOUSE_THEME_JS + "\n</body>\n</html>\n"
    )
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(page)
    print(f"Wrote {out_path}: {len(signals)} signals ({n_out} outside), {len(ledger_rows)} assumptions, "
          f"{len(sources)} sources")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python render_buzz_report.py <report.md> <output.html>")
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as fh:
        render(fh.read(), sys.argv[2])
