"""Draw the home page's code background: six panels of code, three across and two down,
into static/img/code-dark.svg and code-light.svg.

Usage: python scripts/make_code_background.py static/img PANEL PANEL ...
  where each PANEL is "path/to/file:first line:last line:title", e.g. "bot.py:276:335:Reaction Role Bot · bot.py"

The page fixes the picture behind everything, scaled to cover the screen, so the code stays still while the page scrolls.
Only use files from public repositories: the picture is published with the site.
"""
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

SIZE, LINE, CHAR = 16, 24, 0.55          # font size, line height, character width per px of font
COLS, PANEL_W, PANEL_H, GAP, TITLE = 3, 760, 705, 30, 48  # a 16:10 picture, so it covers a screen without much cropping

THEMES = {
    "code-dark.svg": {"text": "#c7d0d9", "keyword": "#b5c69c", "string": "#e0c98f", "comment": "#8a9a73",
                      "panel": "#c7d0d9", "opacity": 0.17},
    "code-light.svg": {"text": "#344851", "keyword": "#3f6c29", "string": "#7d5a2c", "comment": "#6b7a62",
                       "panel": "#344851", "opacity": 0.2},
}
KEYWORDS = set("""and as assert async await break class continue def del elif else except finally for from global if
import in is lambda nonlocal not or pass raise return try while with yield self None True False
do end function local nil then until repeat""".split())
TOKENS = re.compile(r'(?P<comment>#.*|--.*)|(?P<string>"(?:\\.|[^"\\])*"?|\'(?:\\.|[^\'\\])*\'?|\b\d+(?:\.\d+)?\b)'
                    r'|(?P<word>[A-Za-z_]\w*)')


def colored(line, theme):
    """The line as SVG text, with comments, strings, numbers and keywords colored."""
    out, at = [], 0
    for m in TOKENS.finditer(line):
        kind = m.lastgroup
        if kind == "word" and m.group() not in KEYWORDS:
            continue
        if kind == "word":
            kind = "keyword"
        out.append(escape(line[at:m.start()]))
        out.append(f'<tspan fill="{theme[kind]}">{escape(m.group())}</tspan>')
        at = m.end()
    out.append(escape(line[at:]))
    return "".join(out)


def panel(n, spec, theme):
    path, first, last, title = spec.split(":", 3)
    lines = Path(path).read_text("utf-8").expandtabs(4).splitlines()[int(first) - 1:int(last)]
    x = GAP + (n % COLS) * (PANEL_W + GAP)
    y = GAP + (n // COLS) * (PANEL_H + GAP)
    out = [f'<clipPath id="p{n}"><rect x="{x}" y="{y}" width="{PANEL_W}" height="{PANEL_H}" rx="18"/></clipPath>',
           f'<rect x="{x}" y="{y}" width="{PANEL_W}" height="{PANEL_H}" rx="18" fill="{theme["panel"]}" fill-opacity="0.06" '
           f'stroke="{theme["panel"]}" stroke-opacity="0.5" stroke-width="2"/>',
           f'<path d="M{x} {y + TITLE}h{PANEL_W}" stroke="{theme["panel"]}" stroke-opacity="0.5" stroke-width="2"/>',
           f'<text x="{x + 24}" y="{y + 35}" fill="{theme["keyword"]}">{escape(title)}</text>',
           f'<g clip-path="url(#p{n})">']
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip(" "))  # browsers drop leading spaces, so indent by position instead
        out.append(f'<text x="{x + 24 + indent * SIZE * CHAR:g}" y="{y + TITLE + 20 + (i + 1) * LINE}">'
                   f'{colored(line.lstrip(" "), theme)}</text>')
    out.append("</g>")
    return "".join(out)


def svg(specs, theme):
    rows = -(-len(specs) // COLS)
    width = GAP + COLS * (PANEL_W + GAP)
    height = GAP + rows * (PANEL_H + GAP)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
            f'<g font-family="Consolas, Menlo, monospace" font-size="{SIZE}" fill="{theme["text"]}" '
            f'opacity="{theme["opacity"]}">' + "".join(panel(n, s, theme) for n, s in enumerate(specs)) + "</g></svg>\n")


out, specs = Path(sys.argv[1]), sys.argv[2:]
for name, theme in THEMES.items():
    (out / name).write_text(svg(specs, theme), "utf-8")
