"""Austin Wong-Parker's portfolio.

Pages live in templates/ and their text in content/. build.py turns this app
into plain HTML files, so the public site has no server to run.
"""
import json
from datetime import date
import os
import subprocess
from pathlib import Path

from flask import Flask, redirect, render_template

ROOT = Path(__file__).parent

app = Flask(__name__)
app.config["LOCAL_BANNER"] = None  # set only when run locally, never by build.py


def load(name):
    return json.loads((ROOT / "content" / f"{name}.json").read_text(encoding="utf-8"))


@app.template_filter("month")
def month(value):
    """'2024-06' becomes 'Jun 2024', and an empty end date becomes 'Present'."""
    if not value:
        return "Present"
    year, number = value.split("-")
    return f"{MONTHS[int(number) - 1]} {year}"


MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


@app.context_processor
def shared():
    return {"banner": app.config["LOCAL_BANNER"], "site": load("site")}


@app.route("/")
def home():
    jobs = load("experience")["jobs"]
    return render_template("home.html", jobs=jobs,  # every job's title, kept in step with Experience
                           employed=employed(jobs, date.today()),
                           years=years_of_experience(CAREER_START, date.today()))


CAREER_START = date(2020, 6, 1)  # my first full-time software job, June 2020


def years_of_experience(start, today):
    """Years since `start`, rounded up: 4 years and a day already counts as 5. Exactly 4 years is 4.
    It's worked out when the site is built; .github/workflows/scheduled-rebuild.yml rebuilds it each 2 June."""
    whole = age(start, today)
    return whole + (today > start.replace(year=start.year + whole))


def employed(jobs, today):
    """True if a job on the Experience page is current: no end date, or one still to come."""
    return any(not j["end"] or j["end"] > today.strftime("%Y-%m") for j in jobs)


@app.route("/projects")
def projects():
    return render_template("projects.html", projects=load("projects"))


# Each employer's logo, from its LinkedIn page, saved in static/img/logos/ under this name (any image type).
# A job shows the logos of every company it covers; a logo whose file is missing is simply left out.
LOGOS = {"JPMorgan Chase & Co.": "jpmorganchase", "RedShelf": "redshelf", "Travelers Insurance": "travelers",
         "HelpSystems": "helpsystems", "Honeywell": "honeywell", "Comtrol": "comtrol"}


def logos(job):
    """The logo files for a job's companies, as (company, file name) pairs."""
    folder = ROOT / "static" / "img" / "logos"
    found = []
    for company in job.get("covers") or [job["company"]]:
        name = LOGOS.get(company)
        files = sorted(folder.glob(f"{name}.*")) if name and folder.is_dir() else []
        if files:
            found.append((company, files[0].name))
    return found


@app.route("/experience")
def experience():
    content = load("experience")
    for job in content["jobs"]:
        job["logos"] = logos(job)
    return render_template("experience.html", **content)


COOPER_BORN = date(2019, 12, 1)
PHOTOS = (".jpg", ".jpeg", ".png", ".webp")
MAX_PHOTOS = 300  # the most photos Cooper's page shows


def age(born, today):
    """Whole years old on `today`: the number goes up on the birthday itself."""
    return today.year - born.year - ((today.month, today.day) < (born.month, born.day))


@app.route("/cooper")
def cooper():
    """Cooper's page. His age is worked out when the page is built, and every photo in static/img/cooper is shown."""
    folder = ROOT / "static" / "img" / "cooper"
    photos = sorted(p.name for p in folder.iterdir() if p.suffix.lower() in PHOTOS)[:MAX_PHOTOS]
    return render_template("cooper.html", age=age(COOPER_BORN, date.today()), photos=photos)


@app.route("/education")  # address used by the old site
def education():
    return redirect("/experience#education")


@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404


def git(*args):
    result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else ""


def local_banner():
    """Says which copy this is, so a local copy is never mistaken for the public site."""
    branch = git("branch", "--show-current") or "unknown branch"
    if branch == "master":
        return "Local production copy"
    ahead = git("rev-list", "--count", "master..HEAD") or "?"
    label = "UAT: test environment" if branch == "UAT" else f"Working copy: {branch}"
    return f"{label}, {ahead} commit{'' if ahead == '1' else 's'} ahead of master"


if __name__ == "__main__":
    app.config["LOCAL_BANNER"] = local_banner()
    app.run(port=int(os.environ.get("PORT", 5000)))
