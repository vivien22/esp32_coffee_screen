#!/usr/bin/env python3
"""Writes the pages ../docs/test_plan.html and bare_board_test_plan.html, with their .fr.html, and plan_montage.fr.html, from the .md files
(python -m pip install markdown). No argument. Re-run after any edit of a .md; the English .md is the reference."""
import base64
import html
import pathlib
import re

import markdown

DOCS = pathlib.Path(__file__).resolve().parent.parent / "docs"

# (source, output, language, the other page, texts of the bar)
PAGES = [
    ("test_plan.md", "test_plan.html", "en", "test_plan.fr.html", {
        "other": "Français", "checked": "checked", "export": "Export results", "clear": "Clear all",
        "confirm": "Erase every checkbox and value (both languages)?", "contents": "Contents",
        "copied": "Copied to the clipboard.", "select": "Select the text and copy it.",
        "download": "Download", "close": "Close", "header": "Multimeter test plan, results", "value": "value",
        "nostore": "This browser does not save: export before closing the page."}),
    ("test_plan.fr.md", "test_plan.fr.html", "fr", "test_plan.html", {
        "other": "English", "checked": "cochées", "export": "Exporter les résultats", "clear": "Tout effacer",
        "confirm": "Effacer toutes les cases et valeurs (les deux langues) ?", "contents": "Sommaire",
        "copied": "Copié dans le presse-papiers.", "select": "Sélectionnez le texte et copiez-le.",
        "download": "Télécharger", "close": "Fermer", "header": "Plan de test au multimètre, résultats",
        "value": "valeur",
        "nostore": "Ce navigateur n'enregistre pas : exportez avant de fermer la page."}),
]
# The bare board plan: same pages, its steps start with a B so that the storage keys of the two plans never meet
PAGES += [("bare_board_" + s, "bare_board_" + o, lang, "bare_board_" + other, dict(t, header=header))
          for (s, o, lang, other, t), header in zip(PAGES, ("Bare board test plan, results", "Plan de test des cartes nues, résultats"))]
# The assembly plan (French only, steps in M): its link goes to the test plan it refers to
PAGES.append(("plan_montage.fr.md", "plan_montage.fr.html", "fr", "test_plan.fr.html",
              dict(PAGES[1][4], other="Plan de test", header="Plan de montage, résultats")))

STEP = re.compile(r"\*\*([BM]?\d+\.\d+)\b")
ROW_STEP = re.compile(r"^\|\s*\[[ x]\]\s*\|\s*([BM]?\d+\.\d+)\s*\|")
LIST_ITEM = re.compile(r"^\s*(-|\d+\.) ")


class Fields:
    """Numbers the checkboxes and inputs by step and position: the same keys in both languages."""

    def __init__(self):
        self.step, self.count = "0", {}

    def key(self, kind):
        n = self.count.get((self.step, kind), 0) + 1
        self.count[(self.step, kind)] = n
        return "%s:%s%d" % (self.step, kind, n)

    def box(self, mark="[ ]"):
        """[x] in the .md = ticked by default; the page only stores what differs from the default."""
        return '<input type="checkbox" data-k="%s" data-step="%s"%s>' % (self.key("c"), self.step, " checked" if mark == "[x]" else "")

    def blank(self, _=None, extra=""):
        return ('<input type="text" class="blank%s" data-k="%s" data-step="%s" size="7" autocomplete="off" '
                'aria-label="@VALUE@ %s">' % (extra, self.key("v"), self.step, self.step))


def cells(line):
    return [c.strip() for c in line.strip()[1:-1].split("|")]


def prepare(text):
    """Puts the form fields in and adapts the layout to what python-markdown understands."""
    f, out, in_list, table_values, previous = Fields(), [], False, False, ""
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if line.startswith("|"):
            if not previous.startswith("|"):                      # header row: is this a table to fill in?
                block = []
                for other in lines[i:]:
                    if not other.startswith("|"):
                        break
                    block.append(other)
                table_values = (any("[ ]" in b or "[x]" in b for b in block)
                                or cells(block[0])[-1] in ("Measured", "Mesuré"))
            elif not re.match(r"^\|[-| ]+\|$", line):
                m = ROW_STEP.match(line)
                if m:
                    f.step = m.group(1)
                row = cells(line)
                for n, cell in enumerate(row):
                    if cell in ("[ ]", "[x]"):
                        row[n] = f.box(cell)
                    elif table_values and re.fullmatch(r"[/ ]*", cell):
                        row[n] = f.blank(extra=" cell")            # an empty cell is a value to write down
                    else:
                        row[n] = re.sub(r"_{4,}", f.blank, cell)
                line = "| " + " | ".join(row) + " |"
            in_list = False
        else:
            m = STEP.search(line)
            if m and LIST_ITEM.match(line):
                f.step = m.group(1)
            line = re.sub(r"^(\s*- )(\[[ x]\])", lambda m: m.group(1) + f.box(m.group(2)), line)
            line = re.sub(r"_{4,}", f.blank, line)
            indent = len(line) - len(line.lstrip(" "))
            if line.strip():
                if indent and in_list:
                    line = "  " + line                             # 2 spaces in the source, 4 for python-markdown
                elif indent:
                    line = line.lstrip(" ")
                if LIST_ITEM.match(line):
                    if previous.strip() and not in_list:
                        out.append("")                             # a list needs a blank line before it
                    in_list = True
                elif not indent:
                    in_list = False
        out.append(line)
        previous = lines[i]
    return "\n".join(out)


CSS = """
:root{color-scheme:light dark;--bg:#fff;--fg:#151515;--line:#999;--head:#ececec;--code:#f0f0f0;--link:#0b57a4;--note:#f6f6f6}
@media (prefers-color-scheme:dark){:root{--bg:#141414;--fg:#e8e8e8;--line:#666;--head:#2a2a2a;--code:#262626;--link:#8ab8ff;--note:#1f1f1f}}
body{font:16px/1.5 "Segoe UI",system-ui,Arial,sans-serif;max-width:1000px;margin:0 auto;padding:0 14px 60px;background:var(--bg);color:var(--fg)}
a{color:var(--link)}
h1{font-size:1.6em;line-height:1.25}h2{border-bottom:2px solid var(--line);margin-top:2em;line-height:1.3}
h2,h3{scroll-margin-top:70px}
hr{border:0;border-top:1px solid var(--line)}
blockquote{margin:0;padding:6px 12px;border-left:4px solid var(--line);background:var(--note)}blockquote p{margin:0}
code{background:var(--code);padding:1px 4px;border-radius:3px;overflow-wrap:anywhere;font-size:.92em}
.scroll{overflow-x:auto;margin:1em 0}
table{border-collapse:collapse;width:100%}
td,th{border:1px solid var(--line);padding:5px 7px;vertical-align:top;text-align:left}th{background:var(--head)}
li{margin:.4em 0}ul{padding-left:1.2em}li.task{list-style:none;margin-left:-1.2em;padding-left:1.9em;text-indent:0;position:relative}
li.task input[type=checkbox]:first-of-type{position:absolute;left:0;top:.15em;margin:0}
input[type=checkbox]{width:1.25em;height:1.25em}
input.blank{font:inherit;width:6.5em;max-width:100%;border:0;border-bottom:2px solid var(--line);background:var(--note);color:inherit;padding:0 4px;text-align:center}
input.blank.cell{width:100%;min-width:4.5em;box-sizing:border-box}
#bar{position:sticky;top:0;z-index:2;background:var(--bg);border-bottom:2px solid var(--line);padding:8px 0;display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center}
#bar .count{font-weight:700;flex:1 1 9em}
button{font:inherit;padding:5px 12px;border:1px solid var(--line);border-radius:6px;background:var(--head);color:var(--fg);cursor:pointer}
nav ul{padding-left:1.2em}
#panel{border:2px solid var(--line);padding:10px;margin:10px 0}#panel[hidden]{display:none}
#panel textarea{width:100%;box-sizing:border-box;height:14em;font:13px/1.4 Consolas,monospace;background:var(--note);color:inherit}
@media (max-width:600px){body{font-size:15px;padding:0 8px 40px}td,th{padding:4px;font-size:.9em}}
@page{margin:12mm}
@media print{
:root{color-scheme:light;--bg:#fff;--fg:#000;--line:#555;--head:#e6e6e6;--code:#f2f2f2;--link:#000;--note:#fff}
body{font-size:10.5pt;max-width:none;padding:0}
#bar,#panel,nav,hr{display:none}
h2{break-before:page;margin-top:0}h2,h3{break-after:avoid}
tr,li,blockquote{break-inside:avoid}thead{display:table-header-group}
.scroll{overflow:visible}
input.blank{border-bottom:1px solid #000}
*{-webkit-print-color-adjust:exact;print-color-adjust:exact}
}
"""

JS = """
(function(){
var T=@TEXTS@, P="testplan:", fields=[].slice.call(document.querySelectorAll("input[data-k]")), ok=true;
function get(k){try{return localStorage.getItem(P+k)}catch(e){ok=false;return null}}
function set(k,v){try{if(v)localStorage.setItem(P+k,v);else localStorage.removeItem(P+k)}catch(e){ok=false}}
function count(){var b=fields.filter(function(e){return e.type=="checkbox"});
 document.getElementById("count").textContent=b.filter(function(e){return e.checked}).length+" / "+b.length+" "+T.checked+(ok?"":" - "+T.nostore)}
function load(){fields.forEach(function(e){var v=get(e.dataset.k);if(e.type=="checkbox")e.checked=v?v=="1":e.defaultChecked;else e.value=v||""});count()}
function save(ev){var e=ev.target;if(!e.dataset||!e.dataset.k)return;set(e.dataset.k,e.type=="checkbox"?(e.checked==e.defaultChecked?"":e.checked?"1":"0"):e.value);count()}
document.addEventListener("input",save);document.addEventListener("change",save);
addEventListener("storage",load);addEventListener("pageshow",load);
function report(){var steps=[],by={};
 fields.forEach(function(e){var s=e.dataset.step;if(!by[s]){by[s]={boxes:[],values:[]};steps.push(s)}
  if(e.type=="checkbox")by[s].boxes.push(e.checked?"[x]":"[ ]");else by[s].values.push(e.value.trim()||"-")});
 return T.header+" ("+new Date().toLocaleString()+")\\n"+steps.map(function(s){
  return s+"\\t"+(by[s].boxes.join("")||"   ")+(by[s].values.length?"\\t"+T.value+": "+by[s].values.join(" | "):"")}).join("\\n")+"\\n"}
var panel=document.getElementById("panel"),area=panel.querySelector("textarea");
document.getElementById("export").onclick=function(){area.value=report();panel.hidden=false;area.focus();area.select();
 var done=false;try{done=document.execCommand("copy")}catch(e){}
 document.getElementById("said").textContent=done?T.copied:T.select;
 var a=document.getElementById("download");a.href="data:text/plain;charset=utf-8,"+encodeURIComponent(area.value);
 scrollTo(0,0)};
document.getElementById("close").onclick=function(){panel.hidden=true};
document.getElementById("clear").onclick=function(){if(!confirm(T.confirm))return;
 fields.forEach(function(e){set(e.dataset.k,e.defaultChecked?"0":"")});load()};
load();
})();
"""


def embed(m):
    data = base64.b64encode((DOCS / m[2]).read_bytes()).decode("ascii")
    return '%sdata:image/png;base64,%s" style="max-width:100%%"' % (m[1], data)


def render(source, lang, other, t):
    text = (DOCS / source).read_text(encoding="utf-8")
    md = markdown.Markdown(extensions=["tables", "sane_lists", "toc"])
    body = md.convert(prepare(text)).replace("@VALUE@", t["value"])
    body = body.replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")
    body = re.sub(r'<li>(\s*(?:<p>)?<input type="checkbox")', r'<li class="task">\1', body)
    body = re.sub(r'(<img [^>]*?src=")([^":]+)"', embed, body)                      # the page stays a single file
    for md_name, html_name, *_ in PAGES:
        body = body.replace('href="%s"' % md_name, 'href="%s"' % html_name)
    title = re.search(r"^# (.+)$", text, re.M).group(1)
    toc = "".join('<li><a href="#%s">%s</a></li>' % (s["id"], s["name"])
                  for top in md.toc_tokens for s in top["children"])
    texts = "{" + ",".join('"%s":"%s"' % (k, t[k].replace("\\", "\\\\").replace('"', '\\"'))
                           for k in ("checked", "confirm", "copied", "select", "header", "value", "nostore")) + "}"
    nav = '<nav><p><strong>%s</strong></p><ul>%s</ul></nav>' % (t["contents"], toc)
    body = body.replace("<h2 ", nav + "\n<h2 ", 1)
    esc = html.escape
    return "\n".join([
        "<!DOCTYPE html>",
        '<html lang="%s">' % lang,
        '<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
        "<title>%s</title>" % esc(title),
        "<style>%s</style></head>" % CSS,
        "<body>",
        '<div id="bar"><span class="count" id="count"></span><a href="%s">%s</a>' % (other, t["other"]) +
        '<button id="export" type="button">%s</button><button id="clear" type="button">%s</button></div>'
        % (t["export"], t["clear"]),
        '<div id="panel" hidden><p><span id="said"></span> <a id="download" download="test_plan_results.txt">%s</a> '
        '<button id="close" type="button">%s</button></p><textarea readonly></textarea></div>'
        % (t["download"], t["close"]),
        body,
        "<script>%s</script>" % JS.replace("@TEXTS@", texts),
        "</body></html>",
        ""])


def main():
    for source, output, lang, other, texts in PAGES:
        path = DOCS / output
        path.write_bytes(render(source, lang, other, texts).encode("utf-8"))
        print(path)


if __name__ == "__main__":
    main()
