"""Zet de wettekst en de Catala-code van elk bestand in src/ naast elkaar in één HTML-pagina.

Gebruik:  python tools/naast_elkaar.py            -> schrijft weergave/index.html
De inhoud komt rechtstreeks uit de .catala_en-bestanden; er wordt niets overgetypt.
"""
import html
import io
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = [
    ("personenbelasting", "Personenbelasting 2026", "src/personenbelasting_2026.catala_en"),
    ("erfrecht", "Erfrecht: reserve", "src/erfrecht_reserve.catala_en"),
    ("eig-pb", "Eigenschappen belasting", "tests/eigenschappen_personenbelasting.catala_en"),
    ("eig-erf", "Eigenschappen erfrecht", "tests/eigenschappen_erfrecht.catala_en"),
]

KEYWORDS = (
    "declaration scope structure enumeration data input output internal context content "
    "depends on definition equals under condition consequence if then else assertion "
    "list of among such that number not and or exists for all with is rule fulfilled "
    "exception label output of money decimal integer boolean date duration"
).split()
KW_RE = re.compile(r"\b(" + "|".join(sorted(set(KEYWORDS), key=len, reverse=True)) + r")\b")
TOKEN_RE = re.compile(r"(#[^\n]*)|(\$[\d,]+(?:\.\d+)?|\b\d[\d,]*(?:\.\d+)?%?)|([A-Za-z_][\w.]*)|(.)", re.S)


def highlight(code: str) -> str:
    out = []
    for comment, number, word, other in TOKEN_RE.findall(code):
        if comment:
            out.append(f'<span class="c">{html.escape(comment)}</span>')
        elif number:
            out.append(f'<span class="n">{html.escape(number)}</span>')
        elif word:
            w = html.escape(word)
            if word in KEYWORDS:
                out.append(f'<span class="k">{w}</span>')
            elif word[:1].isupper():
                out.append(f'<span class="t">{w}</span>')
            else:
                out.append(w)
        else:
            out.append(html.escape(other))
    return "".join(out)


def inline(text: str) -> str:
    t = html.escape(text)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    return t


def prose(lines: list[str]) -> str:
    """Minimale markdown: alinea's en opsommingen."""
    out, para, items = [], [], []

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
            items.clear()

    for raw in lines:
        line = raw.rstrip()
        if not line.strip():
            flush()
        elif re.match(r"^\s*- ", line):
            if para:
                flush()
            items.append(line.strip()[2:])
        elif items and line.startswith("  "):
            items[-1] += " " + line.strip()
        else:
            if items:
                flush()
            para.append(line.strip())
    flush()
    return "".join(out)


def weave(path: pathlib.Path):
    """Geeft (titel, rijen) terug. Een rij is ('kop', niveau, tekst) of ('paar', html_wet, html_code, soort)."""
    text = io.open(path, encoding="utf-8").read()
    rows, buf, title = [], [], None
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("> "):
            i += 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*)", line)
        if m:
            if buf and any(l.strip() for l in buf):
                rows.append(("paar", prose(buf), "", ""))
            buf = []
            level = len(m.group(1))
            if level == 1 and title is None:
                title = m.group(2)
            else:
                rows.append(("kop", level, m.group(2)))
            i += 1
            continue
        if line.startswith("```catala"):
            kind = "metadata" if "metadata" in line else "code"
            j = i + 1
            code = []
            while j < len(lines) and not lines[j].startswith("```"):
                code.append(lines[j])
                j += 1
            rows.append(("paar", prose(buf), highlight("\n".join(code).strip("\n")), kind))
            buf = []
            i = j + 1
            continue
        buf.append(line)
        i += 1
    if buf and any(l.strip() for l in buf):
        rows.append(("paar", prose(buf), "", ""))
    return title or path.stem, rows


def render_doc(slug, label, rel):
    title, rows = weave(ROOT / rel)
    parts = [f'<section class="doc" id="{slug}"><header class="dochead"><h2>{inline(title)}</h2>'
             f'<p class="src"><code>{html.escape(rel)}</code></p></header>']
    for row in rows:
        if row[0] == "kop":
            _, level, text = row
            parts.append(f'<h{min(level + 1, 4)} class="art">{inline(text)}</h{min(level + 1, 4)}>')
        else:
            _, wet, code, kind = row
            codecell = (f'<div class="code {kind}"><span class="tag">'
                        f'{"declaratie" if kind == "metadata" else "Catala"}</span><pre>{code}</pre></div>'
                        if code else '<div class="code leeg"></div>')
            parts.append(f'<div class="rij"><div class="wet">{wet}</div>{codecell}</div>')
    parts.append("</section>")
    return "".join(parts)


def main():
    tpl = io.open(ROOT / "tools" / "naast_elkaar.html", encoding="utf-8").read()
    nav = "".join(f'<a href="#{s}">{html.escape(l)}</a>' for s, l, _ in DOCS)
    body = "".join(render_doc(*d) for d in DOCS)
    out = ROOT / "weergave" / "index.html"
    out.parent.mkdir(exist_ok=True)
    io.open(out, "w", encoding="utf-8", newline="\n").write(tpl.replace("{{NAV}}", nav).replace("{{BODY}}", body))
    print(out)


if __name__ == "__main__":
    sys.exit(main())
