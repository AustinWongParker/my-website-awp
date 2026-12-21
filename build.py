"""Build the public version of the site: plain files in _site/ for Render.

Run it with: python build.py
Render runs it on every push to master (see render.yaml).
"""
import shutil
from html import escape
from pathlib import Path

from app import app

ROOT = Path(__file__).parent

REDIRECT_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Redirecting</title>
<meta http-equiv="refresh" content="0; url={url}">
<link rel="canonical" href="{url}">
</head>
<body><p>Redirecting to <a href="{url}">{url}</a></p></body>
</html>
"""


def page_paths():
    return sorted(
        rule.rule
        for rule in app.url_map.iter_rules()
        if rule.endpoint != "static" and not rule.arguments
    )


def build(out):
    """Write every page and static file into the folder `out`."""
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(ROOT / "static", out / "static")
    client = app.test_client()
    for path in page_paths():
        response = client.get(path)
        # "/" becomes index.html and "/projects" becomes projects.html
        target = out / ((path.strip("/") or "index") + ".html")
        if response.status_code == 200:
            target.write_bytes(response.data)
        elif 300 <= response.status_code < 400:
            # A static host can't send redirects by itself, so write a page that forwards instead
            target.write_text(REDIRECT_PAGE.format(url=escape(response.location)), encoding="utf-8")
        else:
            raise SystemExit(f"{path} returned {response.status_code}, stopping the build")
    # Shown for addresses that don't exist
    (out / "404.html").write_bytes(client.get("/404").data)


if __name__ == "__main__":
    build(ROOT / "_site")
    print("Done. The site is in _site/")
