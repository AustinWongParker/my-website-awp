"""Compare the Experience page with your LinkedIn data export, and update it to match.

LinkedIn doesn't let scripts read profiles, so this reads the export it emails you instead:
LinkedIn > Settings > Data privacy > Get a copy of your data > Positions. Keep the file outside this repo.

    python scripts/linkedin_sync.py <export .zip, folder or Positions.csv>           shows what differs
    python scripts/linkedin_sync.py <export .zip, folder or Positions.csv> --apply   updates content/experience.json

Only titles, companies, places and dates come from LinkedIn. The summaries, stack lines and bullet points on the
site are yours and are never changed. A job on LinkedIn that the site doesn't have is added with LinkedIn's
description as its summary, ready for you to fill in. A job on the site that LinkedIn doesn't have is only reported.
Companies listed in "linkedin_skip" in experience.json are left off the site.
"""
import argparse
import csv
import io
import json
import re
import sys
import zipfile
from pathlib import Path

EXPERIENCE = Path(__file__).resolve().parent.parent / "content" / "experience.json"
MONTHS = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
STATES = {
    "alabama": "AL", "alaska": "AK", "arizona": "AZ", "arkansas": "AR", "california": "CA", "colorado": "CO",
    "connecticut": "CT", "delaware": "DE", "florida": "FL", "georgia": "GA", "hawaii": "HI", "idaho": "ID",
    "illinois": "IL", "indiana": "IN", "iowa": "IA", "kansas": "KS", "kentucky": "KY", "louisiana": "LA",
    "maine": "ME", "maryland": "MD", "massachusetts": "MA", "michigan": "MI", "minnesota": "MN",
    "mississippi": "MS", "missouri": "MO", "montana": "MT", "nebraska": "NE", "nevada": "NV",
    "new hampshire": "NH", "new jersey": "NJ", "new mexico": "NM", "new york": "NY", "north carolina": "NC",
    "north dakota": "ND", "ohio": "OH", "oklahoma": "OK", "oregon": "OR", "pennsylvania": "PA",
    "rhode island": "RI", "south carolina": "SC", "south dakota": "SD", "tennessee": "TN", "texas": "TX",
    "utah": "UT", "vermont": "VT", "virginia": "VA", "washington": "WA", "west virginia": "WV",
    "wisconsin": "WI", "wyoming": "WY", "district of columbia": "DC"}


def read_positions(path):
    """The rows of Positions.csv, from the export's zip, its unzipped folder, or the file itself."""
    path = Path(path)
    if path.is_dir():
        found = sorted(path.rglob("Positions.csv"))
        if not found:
            sys.exit(f"No Positions.csv in {path}")
        text = found[0].read_text(encoding="utf-8-sig")
    elif path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as z:  # only Positions.csv is read; the rest of the export is left alone
            names = [n for n in z.namelist() if n.rsplit("/", 1)[-1] == "Positions.csv"]
            if not names:
                sys.exit(f"No Positions.csv in {path}. Ask LinkedIn for an export that includes Positions.")
            text = z.read(names[0]).decode("utf-8-sig")
    else:
        text = path.read_text(encoding="utf-8-sig")
    return [{k.strip(): (v or "").strip() for k, v in row.items() if k} for row in csv.DictReader(io.StringIO(text))]


def month(text):
    """LinkedIn's 'Jun 2024' as '2024-06'. Empty means the job is current. A year alone counts as January."""
    text = text.strip()
    if not text:
        return ""
    m = re.fullmatch(r"([A-Za-z]{3})[a-z]* (\d{4})", text)
    if m and m[1].lower() in MONTHS:
        return f"{m[2]}-{MONTHS[m[1].lower()]:02d}"
    if re.fullmatch(r"\d{4}", text):
        return f"{text}-01"
    raise ValueError(f"Can't read the date {text!r}")


def place(text):
    """'Houston, Texas, United States' as 'Houston, TX'. Anything else is kept as LinkedIn wrote it."""
    parts = [p.strip() for p in text.split(",") if p.strip()]
    if parts and parts[-1] in ("United States", "USA", "US"):
        parts = parts[:-1]
    if len(parts) == 2 and parts[1].lower() in STATES:
        parts[1] = STATES[parts[1].lower()]
    return ", ".join(parts)


def key(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def same_company(a, b):
    """'JPMorgan Chase & Co.' matches 'JPMorgan Chase', and 'Travelers' matches 'Travelers Insurance'."""
    a, b = key(a), key(b)
    return bool(a and b) and (a == b or a.startswith(b + " ") or b.startswith(a + " "))


def from_linkedin(row):
    return {"title": row.get("Title", ""), "company": row.get("Company Name", ""),
            "place": place(row.get("Location", "")), "start": month(row.get("Started On", "")),
            "end": month(row.get("Finished On", "")), "description": row.get("Description", "")}


def compare(experience, rows):
    """What differs: (changes to make, jobs to add, site jobs LinkedIn doesn't have)."""
    skip = experience.get("linkedin_skip", [])
    jobs = experience["jobs"]
    seen, changes, new = set(), [], []
    grouped = {}  # site job index -> LinkedIn jobs it covers, for a combined entry such as the internships
    for row in rows:
        li = from_linkedin(row)
        if any(same_company(li["company"], s) for s in skip):
            continue
        match = next((i for i, j in enumerate(jobs) if same_company(li["company"], j["company"])
                      and key(li["title"]) == key(j["title"])), None)
        if match is None:
            match = next((i for i, j in enumerate(jobs) if any(same_company(li["company"], c)
                                                                for c in j.get("covers", []))), None)
            if match is not None:
                grouped.setdefault(match, []).append(li)
                continue
        if match is None:
            new.append(li)
            continue
        seen.add(match)
        for field in ("start", "end", "place"):
            if field == "place" and (not li["place"] or key(li["place"]) == key(jobs[match]["place"])):
                continue
            if li[field] != jobs[match][field]:
                changes.append((match, field, jobs[match][field], li[field]))
    for i, covered in grouped.items():  # a combined entry spans from its first job's start to its last job's end
        seen.add(i)
        start = min(li["start"] for li in covered)
        end = "" if any(not li["end"] for li in covered) else max(li["end"] for li in covered)
        for field, value in (("start", start), ("end", end)):
            if value != jobs[i][field]:
                changes.append((i, field, jobs[i][field], value))
    missing = [j for i, j in enumerate(jobs) if i not in seen]
    return changes, new, missing


def apply(experience, changes, new):
    jobs = experience["jobs"]
    for i, field, _, value in changes:
        jobs[i][field] = value
    for li in new:
        summary = li["description"].split("\n", 1)[0].strip()
        jobs.append({"title": li["title"], "company": li["company"], "place": li["place"], "start": li["start"],
                     "end": li["end"], "summary": summary, "stack": "", "points": []})
    jobs.sort(key=lambda j: (j["end"] or "9999-99", j["start"]), reverse=True)  # current jobs first, then newest


def show(value):
    return value or "Present"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("export", help="LinkedIn data export: the .zip, its unzipped folder, or Positions.csv")
    parser.add_argument("--apply", action="store_true", help="update content/experience.json")
    parser.add_argument("--experience", default=EXPERIENCE, type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    experience = json.loads(args.experience.read_text(encoding="utf-8"))
    changes, new, missing = compare(experience, read_positions(args.export))
    jobs = experience["jobs"]
    for i, field, old, value in changes:
        print(f"Change  {jobs[i]['title']}, {jobs[i]['company']}: {field} {show(old)} -> {show(value)}")
    for li in new:
        print(f"Add     {li['title']}, {li['company']} ({show(li['start'])} – {show(li['end'])})")
    for j in missing:
        print(f"Not on LinkedIn (left as is): {j['title']}, {j['company']}")
    if not (changes or new):
        print("The Experience page already matches LinkedIn.")
        return 0
    if not args.apply:
        print("\nRun again with --apply to make these changes.")
        return 0
    apply(experience, changes, new)
    args.experience.write_text(json.dumps(experience, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nUpdated {args.experience.name}.", "Fill in the summary, stack and points of added jobs." if new else "")
    return 0


if __name__ == "__main__":
    sys.exit(main())
