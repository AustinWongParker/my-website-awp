"""Draw one Python file as the home page's code background: static/img/code-dark.svg and code-light.svg.

Usage: python scripts/make_code_background.py <file.py> static/img [first line]

The picture starts at the first line given (default 1), so it can open on an interesting part of the file.

The page stretches the picture to its full width, and the file is long enough to run past the bottom of the page.
Only use a file from a public repository: the picture is published with the site.
"""
import io
import keyword
import sys
import tokenize
from pathlib import Path
from xml.sax.saxutils import escape

SIZE, LINE, MARGIN, CHAR = 18, 27, 40, 0.55  # font size, line height, left/top margin, character width per px of font

THEMES = {
    "code-dark.svg": {"text": "#c7d0d9", "keyword": "#b5c69c", "string": "#e0c98f", "comment": "#8a9a73", "opacity": 0.17},
    "code-light.svg": {"text": "#344851", "keyword": "#3f6c29", "string": "#7d5a2c", "comment": "#6b7a62", "opacity": 0.2},
}


def kinds(source):
    """Each character's kind: keyword, string, comment or plain text."""
    lines = source.splitlines()
    marks = [[None] * len(line) for line in lines]
    for tok in tokenize.generate_tokens(io.StringIO(source).readline):
        if tok.type == tokenize.STRING or tok.type == tokenize.NUMBER:
            kind = "string"
        elif tok.type == tokenize.COMMENT:
            kind = "comment"
        elif tok.type == tokenize.NAME and (keyword.iskeyword(tok.string) or tok.string in ("self", "None", "True", "False")):
            kind = "keyword"
        else:
            continue
        (r1, c1), (r2, c2) = tok.start, tok.end
        for r in range(r1, r2 + 1):
            row = marks[r - 1]
            for c in range(c1 if r == r1 else 0, c2 if r == r2 else len(row)):
                if c < len(row):
                    row[c] = kind
    return lines, marks


def svg(lines, marks, theme):
    width = MARGIN * 2 + round(max(map(len, lines)) * SIZE * CHAR)
    height = MARGIN * 2 + len(lines) * LINE
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
           f'<g font-family="Consolas, Menlo, monospace" font-size="{SIZE}" fill="{theme["text"]}" '
           f'opacity="{theme["opacity"]}" xml:space="preserve" style="white-space:pre">']
    for n, (line, row) in enumerate(zip(lines, marks)):
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip(" "))  # browsers drop leading spaces, so indent by position instead
        parts, start = [], indent
        for i in range(indent + 1, len(line) + 1):
            if i == len(line) or row[i] != row[start]:
                text = escape(line[start:i])
                parts.append(f'<tspan fill="{theme[row[start]]}">{text}</tspan>' if row[start] else text)
                start = i
        out.append(f'<text x="{MARGIN + indent * SIZE * CHAR:g}" y="{MARGIN + (n + 1) * LINE - 7}">{"".join(parts)}</text>')
    out.append("</g></svg>\n")
    return "".join(out)


source = Path(sys.argv[1]).read_text("utf-8").expandtabs(4)
first = int(sys.argv[3]) if len(sys.argv) > 3 else 1
lines, marks = kinds(source)  # the whole file is read, so strings and comments are colored right
lines, marks = lines[first - 1:], marks[first - 1:]
for name, theme in THEMES.items():
    (Path(sys.argv[2]) / name).write_text(svg(lines, marks, theme), "utf-8")
