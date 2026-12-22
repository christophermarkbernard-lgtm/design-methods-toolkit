#!/usr/bin/env python3
"""
Render a Trends Matrix (Vijay Kumar, 101 Design Methods, method 1.9) as one
self-contained, editable HTML page in the toolkit house style shared by all five
renderers (see the HOUSE STYLE block below).

Input is the MATRIX_DATA object (see the schema in SKILL.md) saved as JSON.
The page embeds that object as inert JSON and builds the grid in the browser,
so every edit the PM makes (header fields, trend text, implications, signal
ratings, insight overlays, added or removed trends) lands in one data object.
The Download JSON button exports that object in the same shape as the input,
which is what the downstream skills (Initial Opportunity Map, Intent
Statement) read.

Usage:
    python render_trends_matrix.py matrix.json output.html

Validation problems that would hide content or misstate evidence are printed
to stderr as warnings; a cell key that matches no row and column is an error.
"""
import html
import json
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


SIGNALS = ("strong", "moderate", "weak")
CELL_SEP = " ||| "
_URL_RE = re.compile(r"^https?://", re.I)


def warn(msg):
    print(f"warning: {msg}", file=sys.stderr)


def text_of(value):
    return value.strip() if isinstance(value, str) else ""


def normalize(data):
    """Validate MATRIX_DATA and return a cleaned copy."""
    if not isinstance(data, dict):
        raise ValueError("MATRIX_DATA must be a JSON object")

    rows = []
    for r in data.get("rows") or []:
        if isinstance(r, str):
            r = {"name": r}
        if isinstance(r, dict) and text_of(r.get("name")):
            rows.append({"name": text_of(r.get("name")), "hint": text_of(r.get("hint"))})
    columns = [text_of(c) for c in (data.get("columns") or []) if text_of(c)]
    if not rows or not columns:
        raise ValueError("MATRIX_DATA needs at least one row and one column")
    row_names = {r["name"] for r in rows}
    col_names = set(columns)

    seen_ids = set()

    def unique_id(prefix, raw):
        base = re.sub(r"[^A-Za-z0-9_-]", "", text_of(raw)) or prefix
        candidate, n = base, 2
        while candidate in seen_ids:
            candidate, n = f"{base}-{n}", n + 1
        seen_ids.add(candidate)
        return candidate

    cells = {}
    raw_cells = data.get("cells") or {}
    if not isinstance(raw_cells, dict):
        raise ValueError("cells must be an object keyed by 'Row ||| Column'")
    for key, trends in raw_cells.items():
        parts = key.split(CELL_SEP)
        if len(parts) != 2 or parts[0] not in row_names or parts[1] not in col_names:
            raise ValueError(
                f"cell key {key!r} doesn't match a row and a column. Keys are "
                f"'<row>{CELL_SEP}<column>' using these exact names. Rows: "
                f"{sorted(row_names)}. Columns: {columns}."
            )
        cleaned = []
        for t in trends or []:
            if not isinstance(t, dict) or not text_of(t.get("text")):
                continue
            label = text_of(t.get("text"))[:50]
            signal = text_of(t.get("signal")).lower()
            if signal not in SIGNALS:
                warn(f"{label!r}: signal {t.get('signal')!r} isn't strong/moderate/weak; set to moderate")
                signal = "moderate"
            url = text_of(t.get("sourceUrl"))
            source = text_of(t.get("source"))
            basis = text_of(t.get("basis"))
            if url and not _URL_RE.match(url):
                warn(f"{label!r}: dropped sourceUrl that isn't http(s)")
                url = ""
            if url and basis:
                warn(f"{label!r}: has both a sourceUrl and a basis; kept the source")
                basis = ""
            if not url and source and not basis:
                warn(f"{label!r}: source label without a URL; treated it as the basis")
                basis, source = source, ""
            if not url and not basis:
                warn(f"{label!r}: no sourceUrl and no basis; labeled it inference")
                basis = "inference"
            if not url:
                source = ""
            if signal == "strong" and not url:
                warn(f"{label!r}: rated strong with no cited source")
            cleaned.append({
                "id": unique_id("t", t.get("id")),
                "text": text_of(t.get("text")),
                "signal": signal,
                "implication": text_of(t.get("implication")),
                "source": source,
                "sourceUrl": url,
                "basis": basis,
            })
        if cleaned:
            cells[key] = cleaned

    insights = []
    for ins in data.get("insights") or []:
        if not isinstance(ins, dict) or not (text_of(ins.get("title")) or text_of(ins.get("body"))):
            continue
        tags = [text_of(x) for x in (ins.get("tags") or []) if text_of(x)]
        insights.append({
            "id": unique_id("i", ins.get("id")),
            "title": text_of(ins.get("title")),
            "body": text_of(ins.get("body")),
            "tags": tags,
        })

    return {
        "project": text_of(data.get("project")),
        "horizon": text_of(data.get("horizon")),
        "decision": text_of(data.get("decision")),
        "rows": rows,
        "columns": columns,
        "cells": cells,
        "insights": insights,
    }


def embed_json(obj):
    """Serialize for a <script type="application/json"> block. Escaping <, >,
    & and the two JS line separators keeps text such as '</script>' inside
    the data from ever closing the tag (same approach as Django json_script)."""
    s = json.dumps(obj, ensure_ascii=False)
    return (s.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
             .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
__META__
<title>__TITLE__</title>
__HEADJS__
<style>
__HOUSE_CSS__
/* Trends Matrix visualization: the grid, trend cards, editing, export panel */
.toolbar{display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin-bottom:14px}
.tool{background:var(--card-bg);border:1px solid var(--border-2);color:var(--ink);border-radius:999px;padding:7px 16px;font-size:13px;font-weight:700;cursor:pointer}
.tool:hover{border-color:var(--accent)}
.export{max-width:900px;margin:0 auto 18px;background:var(--card-bg);border:1px solid var(--border-2);border-radius:12px;padding:12px 14px}
.export-head{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:8px;font-size:12.5px;color:var(--body-text-2)}
.export textarea{width:100%;min-height:160px;resize:vertical;background:var(--page-bg);color:var(--body-text);border:1px solid var(--border);border-radius:8px;padding:10px;font:12px/1.5 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.matrix-wrap{overflow-x:auto;border:1px solid var(--border);border-radius:14px;background:var(--wash)}
.matrix{display:grid;min-width:min-content}
.corner,.col-head,.row-head,.cell{border-right:1px solid var(--border-soft);border-bottom:1px solid var(--border-soft)}
.corner,.col-head{background:var(--band)}
.corner{position:sticky;left:0;z-index:2}
.col-head{padding:12px 14px;font-weight:800;font-size:13.5px;color:var(--ink)}
.row-head{position:sticky;left:0;z-index:1;background:var(--band-2);padding:14px}
.row-name{font-weight:800;font-size:14px;color:var(--accent-text);margin-bottom:4px}
.row-hint{font-size:12px;line-height:1.45;color:var(--muted)}
.cell{padding:10px;display:flex;flex-direction:column;gap:8px;min-width:0}
.trend{background:var(--card-bg);border:1px solid var(--border);border-radius:10px;padding:9px 11px 10px}
.trend-top{display:flex;justify-content:space-between;align-items:center;margin-bottom:6px}
button.sig{cursor:pointer}
.icon-btn{background:none;border:1px solid transparent;color:var(--hint);border-radius:6px;width:26px;height:26px;cursor:pointer;font-size:16px;line-height:1;padding:0}
.icon-btn:hover{color:var(--accent-text);border-color:var(--border-2)}
.trend-text{margin:0 0 6px;font-size:13.5px;line-height:1.45;font-weight:600;color:var(--ink)}
.trend-impl{margin:0 0 8px;font-size:12.5px;line-height:1.45;color:var(--body-text-2)}
.trend-meta{display:flex;gap:6px;align-items:baseline;flex-wrap:wrap;font-size:11.5px;color:var(--muted)}
.add-btn{background:none;border:1px dashed var(--border-2);color:var(--muted);border-radius:8px;padding:6px 10px;font-size:12px;cursor:pointer;text-align:left}
.add-btn:hover{color:var(--accent-text);border-color:var(--accent)}
.editable{outline:none;border-radius:4px;cursor:text;overflow-wrap:anywhere}
.editable:hover{background:var(--field-bg)}
.editable:focus{background:var(--field-bg);box-shadow:0 0 0 2px var(--accent)}
.editable:empty::before{content:attr(data-placeholder);color:var(--hint);font-weight:400;font-style:italic}
.insight-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px;margin-bottom:12px}
.insight{position:relative;overflow:hidden;background:var(--card-bg);border:1px solid var(--border);border-radius:14px;padding:18px 18px 16px}
.insight::before{content:'';position:absolute;top:0;left:0;right:0;height:3px;background:linear-gradient(90deg,var(--accent),transparent)}
.insight-top{display:flex;justify-content:space-between;gap:8px;align-items:flex-start}
.insight-title{margin:0 0 8px;font-size:15.5px;font-weight:800;color:var(--ink);flex:1 1 auto}
.insight-body{margin:0 0 12px;font-size:14px;line-height:1.6;color:var(--body-text)}
@media print{.toolbar,.export,.add-btn,.icon-btn{display:none !important} .matrix-wrap{overflow:visible} .row-head,.corner{position:static} .trend,.insight{break-inside:avoid}}
</style>
</head>
<body>
  __TOGGLE__

  <header>
    <div class="kicker-row"><div class="kicker">TRENDS MATRIX · METHOD 1.9</div></div>
    <h1 id="f-project"></h1>
    <dl class="framing">
      <div class="frame"><dt>Decision this informs</dt><dd id="f-decision"></dd></div>
      <div class="frame"><dt>Horizon</dt><dd id="f-horizon"></dd></div>
    </dl>
    <p class="hint">Click any text to edit it, and click a signal pill to cycle strong, moderate, weak. Edits stay in this page until it reloads, so download the JSON to keep them. The JSON is the copy downstream methods read.</p>
    <div class="toolbar">
      <button class="tool" id="btn-json" type="button">Download JSON</button>
      <button class="tool" id="btn-csv" type="button">Download CSV</button>
      <button class="tool" id="btn-md" type="button">Copy Markdown</button>
    </div>
    <div class="export" id="export" hidden>
      <div class="export-head"><span id="export-status" role="status"></span><button class="icon-btn" id="export-close" type="button" aria-label="Close export panel">&times;</button></div>
      <textarea id="export-text" readonly aria-label="Exported text"></textarea>
    </div>
    <div class="legend key">
      <span><span class="sig sig-strong">Strong</span> well evidenced, already reshaping behavior</span>
      <span><span class="sig sig-moderate">Moderate</span> real but early or contested</span>
      <span><span class="sig sig-weak">Weak</span> a watch item, plausible but thin</span>
      <span><span class="cite">[N]</span> cited source</span>
      <span><span class="basis-tag">inference</span> no cited source</span>
    </div>
  </header>

  <main>
    <div class="matrix-wrap wide"><div class="matrix" id="matrix"></div></div>

    <section class="section">
      <h2>Insight overlays</h2>
      <div class="section-sub">Patterns that cut across cells, and what each one means for the decision above.</div>
      <div class="insight-grid" id="insights"></div>
      <button class="add-btn" id="add-insight" type="button">+ Add insight overlay</button>
    </section>

    <section class="section" id="sources-section">
      <h2>Sources</h2>
      <div class="section-sub">Every source cited above, numbered in grid order. Trends with a basis tag are inference or PM input, so they aren't listed.</div>
      <ol class="citations-list" id="sources"></ol>
    </section>
  </main>

  __NOTE__

<script type="application/json" id="matrix-data">__DATA__</script>
<script>
(function () {
  var state;
  try { state = JSON.parse(document.getElementById('matrix-data').textContent); } catch (e) { state = null; }
  var matrixEl = document.getElementById('matrix');
  if (!state) { matrixEl.textContent = 'This page could not read its matrix data. Re-render it from the JSON spec.'; return; }

  var SEP = ' ||| ';
  var SIGNALS = ['strong', 'moderate', 'weak'];
  var SIGNAL_LABEL = { strong: 'Strong', moderate: 'Moderate', weak: 'Weak' };
  var EDIT_MODE = (function () {
    var d = document.createElement('div');
    d.setAttribute('contenteditable', 'plaintext-only');
    return d.contentEditable === 'plaintext-only' ? 'plaintext-only' : 'true';
  })();
  var pendingFocus = null, focusTarget = null, counter = 0;

  function h(tag, attrs, kids) {
    var el = document.createElement(tag);
    if (attrs) {
      for (var k in attrs) {
        if (!Object.prototype.hasOwnProperty.call(attrs, k)) continue;
        var v = attrs[k];
        if (v === null || v === undefined || v === false) continue;
        if (k === 'text') el.textContent = v;
        else if (k === 'class') el.className = v;
        else if (k.slice(0, 2) === 'on') el.addEventListener(k.slice(2), v);
        else el.setAttribute(k, String(v));
      }
    }
    (kids || []).forEach(function (c) { if (c) el.appendChild(c); });
    return el;
  }
  function clear(el) { while (el.firstChild) el.removeChild(el.firstChild); }
  function safeUrl(u) { return (typeof u === 'string' && /^https?:\/\//i.test(u.trim())) ? u.trim() : ''; }
  function hostOf(u) { var m = /^https?:\/\/([^\/?#]+)/i.exec(u); return m ? m[1] : u; }
  function trendsAt(key) { return state.cells[key] || []; }
  function eachTrend(fn) {
    state.rows.forEach(function (r) {
      state.columns.forEach(function (c) { trendsAt(r.name + SEP + c).forEach(function (t) { fn(r.name, c, t); }); });
    });
  }
  function idTaken(id) {
    var taken = false;
    eachTrend(function (r, c, t) { if (t.id === id) taken = true; });
    state.insights.forEach(function (i) { if (i.id === id) taken = true; });
    return taken;
  }
  function newId(prefix) { var id; do { counter += 1; id = prefix + '-new-' + counter; } while (idTaken(id)); return id; }

  function bindEditable(el, value, label, placeholder, onChange) {
    el.setAttribute('contenteditable', EDIT_MODE);
    el.setAttribute('role', 'textbox');
    el.setAttribute('aria-label', label);
    el.setAttribute('data-placeholder', placeholder || '');
    el.className = (el.className ? el.className + ' ' : '') + 'editable';
    el.textContent = value || '';
    el.addEventListener('input', function () { onChange(el.textContent); });
    el.addEventListener('blur', function () {
      var v = el.textContent.replace(/\s+/g, ' ').trim();
      el.textContent = v;
      onChange(v);
    });
    el.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); el.blur(); } });
    return el;
  }
  function editable(tag, cls, value, label, placeholder, onChange) {
    return bindEditable(h(tag, { 'class': cls }), value, label, placeholder, onChange);
  }

  function citations() {
    var order = [], index = {}, labels = {};
    eachTrend(function (r, c, t) {
      var u = safeUrl(t.sourceUrl);
      if (!u || Object.prototype.hasOwnProperty.call(index, u)) return;
      order.push(u); index[u] = order.length; labels[u] = t.source || '';
    });
    return { order: order, index: index, labels: labels };
  }

  function renderTrend(key, t, cites) {
    if (SIGNALS.indexOf(t.signal) < 0) t.signal = 'moderate';
    var sigBtn = h('button', { type: 'button' });
    function paintSig() {
      sigBtn.className = 'sig sig-' + t.signal;
      sigBtn.textContent = SIGNAL_LABEL[t.signal];
      sigBtn.setAttribute('aria-label', 'Signal strength ' + t.signal + '. Activate to change it.');
    }
    sigBtn.addEventListener('click', function () {
      t.signal = SIGNALS[(SIGNALS.indexOf(t.signal) + 1) % SIGNALS.length];
      paintSig();
    });
    paintSig();
    var del = h('button', { type: 'button', 'class': 'icon-btn', 'aria-label': 'Remove this trend', title: 'Remove trend', text: '\u00d7',
      onclick: function () { removeFrom(state.cells, key, t); } });
    var url = safeUrl(t.sourceUrl), meta;
    if (url) {
      var n = cites.index[url];
      meta = h('div', { 'class': 'trend-meta' }, [
        h('a', { 'class': 'cite', href: '#cite-' + n, text: '[' + n + ']', 'aria-label': 'Source ' + n }),
        h('span', { text: t.source || hostOf(url) })
      ]);
    } else {
      meta = h('div', { 'class': 'trend-meta' }, [h('span', { 'class': 'basis-tag', text: t.basis || 'inference' })]);
    }
    var textEl = editable('p', 'trend-text', t.text, 'Trend statement', 'Write the trend statement', function (v) { t.text = v; });
    if (t.id === pendingFocus) focusTarget = textEl;
    return h('article', { 'class': 'trend' }, [
      h('div', { 'class': 'trend-top' }, [sigBtn, del]),
      textEl,
      editable('p', 'trend-impl', t.implication, 'Implication for the decision', 'What this means for the decision', function (v) { t.implication = v; }),
      meta
    ]);
  }

  function removeFrom(cells, key, t) {
    var list = cells[key] || [], i = list.indexOf(t);
    if (i >= 0) list.splice(i, 1);
    if (!list.length) delete cells[key];
    render();
  }
  function addTrend(key) {
    var t = { id: newId('t'), text: '', signal: 'moderate', implication: '', source: '', sourceUrl: '', basis: 'PM input' };
    if (!state.cells[key]) state.cells[key] = [];
    state.cells[key].push(t);
    pendingFocus = t.id;
    render();
  }

  function renderMatrix(cites) {
    clear(matrixEl);
    matrixEl.setAttribute('style', 'grid-template-columns: minmax(150px, 190px) repeat(' + state.columns.length + ', minmax(240px, 1fr));');
    matrixEl.appendChild(h('div', { 'class': 'corner', 'aria-hidden': 'true' }));
    state.columns.forEach(function (c) { matrixEl.appendChild(h('div', { 'class': 'col-head', text: c })); });
    state.rows.forEach(function (r) {
      matrixEl.appendChild(h('div', { 'class': 'row-head' }, [
        h('div', { 'class': 'row-name', text: r.name }),
        r.hint ? h('div', { 'class': 'row-hint', text: r.hint }) : null
      ]));
      state.columns.forEach(function (c) {
        var key = r.name + SEP + c;
        var cell = h('div', { 'class': 'cell', role: 'group', 'aria-label': r.name + ', ' + c });
        trendsAt(key).forEach(function (t) { cell.appendChild(renderTrend(key, t, cites)); });
        cell.appendChild(h('button', { type: 'button', 'class': 'add-btn', text: '+ Add trend', 'aria-label': 'Add a trend to ' + r.name + ', ' + c,
          onclick: function () { addTrend(key); } }));
        matrixEl.appendChild(cell);
      });
    });
  }

  function renderInsights() {
    var wrap = document.getElementById('insights');
    clear(wrap);
    if (!state.insights.length) {
      wrap.appendChild(h('p', { 'class': 'empty', text: 'No insight overlays yet. Add one once the grid shows a pattern that cuts across cells.' }));
    }
    state.insights.forEach(function (ins) {
      var titleEl = editable('h3', 'insight-title', ins.title, 'Insight title', 'Name the pattern', function (v) { ins.title = v; });
      if (ins.id === pendingFocus) focusTarget = titleEl;
      var del = h('button', { type: 'button', 'class': 'icon-btn', 'aria-label': 'Remove this insight overlay', title: 'Remove insight', text: '\u00d7',
        onclick: function () { var i = state.insights.indexOf(ins); if (i >= 0) state.insights.splice(i, 1); render(); } });
      wrap.appendChild(h('article', { 'class': 'insight' }, [
        h('div', { 'class': 'insight-top' }, [titleEl, del]),
        editable('p', 'insight-body', ins.body, 'Insight overlay', 'What this pattern means for the decision', function (v) { ins.body = v; }),
        (ins.tags && ins.tags.length) ? h('div', { 'class': 'tags' }, ins.tags.map(function (tag) { return h('span', { 'class': 'tag', text: tag }); })) : null
      ]));
    });
  }

  function renderSources(cites) {
    var list = document.getElementById('sources'), sec = document.getElementById('sources-section');
    clear(list);
    if (!cites.order.length) { sec.setAttribute('hidden', ''); return; }
    sec.removeAttribute('hidden');
    cites.order.forEach(function (u, i) {
      list.appendChild(h('li', { id: 'cite-' + (i + 1) }, [
        h('span', { 'class': 'cite-num', text: String(i + 1) }),
        h('span', { 'class': 'src-name', text: cites.labels[u] || hostOf(u) }),
        h('a', { href: u, target: '_blank', rel: 'noopener noreferrer', text: u })
      ]));
    });
  }

  function render() {
    var cites = citations();
    focusTarget = null;
    renderMatrix(cites);
    renderInsights();
    renderSources(cites);
    if (focusTarget) { focusTarget.focus(); }
    pendingFocus = null;
  }

  // --- exports ---
  function slug() {
    return (state.project || 'trends-matrix').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 60) || 'trends-matrix';
  }
  function csvCell(v) {
    var s = (v === null || v === undefined) ? '' : String(v);
    if (/^[=+\-@\t\r]/.test(s)) s = "'" + s;  // keep spreadsheet apps from evaluating cell text as a formula
    return '"' + s.replace(/"/g, '""') + '"';
  }
  function toCSV() {
    var lines = [['row', 'column', 'id', 'text', 'signal', 'implication', 'source', 'sourceUrl', 'basis'].map(csvCell).join(',')];
    eachTrend(function (r, c, t) { lines.push([r, c, t.id, t.text, t.signal, t.implication, t.source, t.sourceUrl, t.basis].map(csvCell).join(',')); });
    return lines.join('\r\n');
  }
  function toMarkdown() {
    var cites = citations(), out = [];
    out.push('# Trends Matrix: ' + (state.project || 'Untitled'));
    out.push('');
    out.push('**Decision:** ' + (state.decision || ''));
    out.push('**Horizon:** ' + (state.horizon || ''));
    state.rows.forEach(function (r) {
      out.push(''); out.push('## ' + r.name);
      state.columns.forEach(function (c) {
        var list = trendsAt(r.name + SEP + c);
        if (!list.length) return;
        out.push(''); out.push('### ' + c);
        list.forEach(function (t) {
          var u = safeUrl(t.sourceUrl);
          var tail = u ? ' [' + cites.index[u] + '](' + u + ')' : ' *(' + (t.basis || 'inference') + ')*';
          out.push('- **' + SIGNAL_LABEL[t.signal] + '.** ' + t.text + (t.implication ? ' Implication: ' + t.implication : '') + tail);
        });
      });
    });
    if (state.insights.length) {
      out.push(''); out.push('## Insight overlays');
      state.insights.forEach(function (i) {
        out.push(''); out.push('### ' + (i.title || 'Untitled insight')); out.push(''); out.push(i.body || '');
        if (i.tags && i.tags.length) { out.push(''); out.push('*Draws on: ' + i.tags.join(', ') + '*'); }
      });
    }
    if (cites.order.length) {
      out.push(''); out.push('## Sources'); out.push('');
      cites.order.forEach(function (u, i) { out.push((i + 1) + '. ' + (cites.labels[u] || hostOf(u)) + ': ' + u); });
    }
    return out.join('\n') + '\n';
  }

  var panel = document.getElementById('export'), panelText = document.getElementById('export-text'), panelStatus = document.getElementById('export-status');
  function showPanel(text, status) {
    panelText.value = text;
    panelStatus.textContent = status;
    panel.removeAttribute('hidden');
  }
  function commitEdit() {
    var a = document.activeElement;
    if (a && a.getAttribute && a.getAttribute('contenteditable')) a.blur();
  }
  function download(text, filename, mime) {
    commitEdit();
    showPanel(text, 'Downloading ' + filename + '. If nothing downloaded, copy the text below instead.');
    try {
      var blob = new Blob([text], { type: mime });
      var url = URL.createObjectURL(blob);
      var a = h('a', { href: url, download: filename });
      document.body.appendChild(a);
      a.click();
      setTimeout(function () { URL.revokeObjectURL(url); a.remove(); }, 1500);
    } catch (e) {
      panelStatus.textContent = 'Downloads are blocked here. Copy the text below and save it as ' + filename + '.';
    }
  }
  function copy(text) {
    commitEdit();
    showPanel(text, 'Copying Markdown to the clipboard.');
    function failed() { panelStatus.textContent = 'The clipboard is blocked here. Select the text below and copy it.'; }
    try {
      navigator.clipboard.writeText(text).then(function () { panelStatus.textContent = 'Copied Markdown to the clipboard. It is also below.'; }, failed);
    } catch (e) { failed(); }
  }
  document.getElementById('btn-json').addEventListener('click', function () { download(JSON.stringify(state, null, 2) + '\n', slug() + '-trends-matrix.json', 'application/json'); });
  document.getElementById('btn-csv').addEventListener('click', function () { download(toCSV(), slug() + '-trends-matrix.csv', 'text/csv'); });
  document.getElementById('btn-md').addEventListener('click', function () { copy(toMarkdown()); });
  document.getElementById('export-close').addEventListener('click', function () { panel.setAttribute('hidden', ''); });
  panelText.addEventListener('focus', function () { panelText.select(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') panel.setAttribute('hidden', ''); });
  document.getElementById('add-insight').addEventListener('click', function () {
    var ins = { id: newId('i'), title: '', body: '', tags: [] };
    state.insights.push(ins);
    pendingFocus = ins.id;
    render();
  });

  // --- header fields ---
  bindEditable(document.getElementById('f-project'), state.project, 'Project', 'Name the product or project', function (v) {
    state.project = v; document.title = (v || 'Untitled') + ' \u00b7 Trends Matrix';
  });
  bindEditable(document.getElementById('f-decision'), state.decision, 'Decision this informs', 'Name the decision this matrix informs', function (v) { state.decision = v; });
  bindEditable(document.getElementById('f-horizon'), state.horizon, 'Horizon', 'Set the time horizon', function (v) { state.horizon = v; });

  render();
})();
</script>
__THEMEJS__
</body>
</html>
"""


def render(data, out_path):
    clean = normalize(data)
    title = html.escape((clean["project"] or "Untitled") + " \u00b7 Trends Matrix")
    note = house_note("Trends Matrix", "1.9", "Rows are forces of change and columns are aspects of the project")
    values = {"TITLE": title, "DATA": embed_json(clean), "META": HOUSE_META, "HEADJS": HOUSE_HEAD_JS,
              "HOUSE_CSS": HOUSE_CSS, "TOGGLE": HOUSE_TOGGLE_HTML, "THEMEJS": HOUSE_THEME_JS, "NOTE": note}
    # one pass over the template, so placeholder-like text inside the data is never re-substituted
    page = re.sub(r"__(TITLE|DATA|META|HEADJS|HOUSE_CSS|TOGGLE|THEMEJS|NOTE)__", lambda m: values[m.group(1)], PAGE)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(page)
    n_trends = sum(len(v) for v in clean["cells"].values())
    n_cited = sum(1 for v in clean["cells"].values() for t in v if t["sourceUrl"])
    print(f"Wrote {out_path}: {len(clean['rows'])} rows x {len(clean['columns'])} columns, "
          f"{n_trends} trends ({n_cited} cited), {len(clean['insights'])} insight overlays")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python render_trends_matrix.py <matrix.json> <output.html>")
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as f:
        spec = json.load(f)
    try:
        render(spec, sys.argv[2])
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)
