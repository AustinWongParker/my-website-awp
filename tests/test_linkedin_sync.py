"""The LinkedIn sync script, run against a made-up export so the tests never need the real one."""
import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import linkedin_sync  # noqa: E402

HEADER = "Company Name,Title,Description,Location,Started On,Finished On\n"
ROWS = [
    'Acme Robotics,Staff Engineer,"Leads the platform team.\nMore detail.","Austin, Texas, United States",Jan 2027,',
    'JPMorgan Chase & Co.,Software Engineer III,,"Houston, Texas, United States",Jun 2024,Jan 2027',
    'JPMorgan Chase & Co.,Software Engineer II,,"Chicago, Illinois, United States",Sep 2022,Jun 2024',
    'RedShelf,Software Engineer,,"Chicago, Illinois, United States",Feb 2022,Jul 2022',
    'Travelers,Software Developer I,,"Saint Paul, Minnesota, United States",Jun 2020,Feb 2022',
    'HelpSystems,Software Engineer Intern,,,Jan 2020,Apr 2020',
    'Honeywell,Software Engineer Intern,,,May 2019,Aug 2019',
    'Comtrol,QA Intern,,,Jan 2018,Dec 2018',
    'ACR Homes,Direct Support Professional,,,Jan 2016,Dec 2017',
]


class LinkedInSync(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        self.experience = self.dir / "experience.json"
        shutil.copy(ROOT / "content" / "experience.json", self.experience)
        self.csv = self.dir / "Positions.csv"
        self.csv.write_text(HEADER + "\n".join(ROWS) + "\n", encoding="utf-8-sig")

    def run_sync(self, export, *flags):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            linkedin_sync.main([str(export), "--experience", str(self.experience), *flags])
        return out.getvalue()

    def jobs(self):
        return json.loads(self.experience.read_text(encoding="utf-8"))["jobs"]

    def test_report_lists_differences_and_changes_nothing(self):
        before = self.experience.read_text(encoding="utf-8")
        report = self.run_sync(self.csv)
        self.assertIn("Software Engineer III, JPMorgan Chase & Co.: end 2026-12 -> 2027-01", report)
        self.assertIn("Software Developer I, Travelers Insurance: end 2022-01 -> 2022-02", report)
        self.assertIn("Add     Staff Engineer, Acme Robotics (2027-01 – Present)", report)
        self.assertNotIn("ACR Homes", report)  # listed in linkedin_skip
        self.assertNotIn("Engineering internships", report)  # Jan 2018 – Apr 2020 already matches
        self.assertNotIn("place", report)  # "Houston, Texas, United States" is "Houston, TX"
        self.assertEqual(before, self.experience.read_text(encoding="utf-8"))

    def test_apply_updates_dates_and_keeps_own_writing(self):
        before = {j["title"]: j for j in self.jobs()}
        self.run_sync(self.csv, "--apply")
        jobs = self.jobs()
        self.assertEqual(jobs[0]["title"], "Staff Engineer")  # current job goes first
        self.assertEqual(jobs[0]["end"], "")
        self.assertEqual(jobs[0]["place"], "Austin, TX")
        self.assertEqual(jobs[0]["summary"], "Leads the platform team.")
        after = {j["title"]: j for j in jobs}
        self.assertEqual(after["Software Engineer III"]["end"], "2027-01")
        for title, job in before.items():
            for field in ("summary", "stack", "points"):
                self.assertEqual(after[title][field], job[field])
        self.assertIn("already matches", self.run_sync(self.csv))

    def test_reads_the_zip_linkedin_sends(self):
        archive = self.dir / "Basic_LinkedInDataExport.zip"
        with zipfile.ZipFile(archive, "w") as z:
            z.write(self.csv, "Positions.csv")
        self.assertIn("Acme Robotics", self.run_sync(archive))

    def test_dates(self):
        self.assertEqual(linkedin_sync.month("Sep 2022"), "2022-09")
        self.assertEqual(linkedin_sync.month(""), "")
        self.assertEqual(linkedin_sync.month("2019"), "2019-01")


if __name__ == "__main__":
    unittest.main()
