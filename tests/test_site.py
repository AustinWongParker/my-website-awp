"""Checks on the built site. Run with: python -m unittest discover tests"""
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import app, load  # noqa: E402
from app import CAREER_START, years_of_experience  # noqa: E402
from build import build  # noqa: E402


class SiteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.out = Path(cls.folder.name) / "site"
        app.config["LOCAL_BANNER"] = None
        build(cls.out)
        cls.pages = {p.name: p.read_text(encoding="utf-8") for p in cls.out.glob("*.html")}

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_every_page_is_built(self):
        self.assertEqual(
            set(self.pages),
            {"index.html", "projects.html", "experience.html", "cooper.html", "education.html", "404.html"},
        )

    def test_links_and_images_inside_the_site_exist(self):
        for name, html in self.pages.items():
            for link in re.findall(r'(?:href|src)="(/[^"#]*)', html):
                target = self.out / (link.strip("/") or "index")
                found = target.is_file() or target.with_name(target.name + ".html").is_file()
                self.assertTrue(found, f"{name} links to {link}, which doesn't exist")

    def test_every_image_has_alt_text_set(self):
        for name, html in self.pages.items():
            for tag in re.findall(r"<img[^>]*>", html):
                self.assertIn("alt=", tag, name)

    def test_all_projects_are_listed(self):
        for project in load("projects"):
            for item in [project, *project.get("parts", [])]:
                self.assertIn(item["name"], self.pages["projects.html"])

    def test_project_links_open_in_a_new_tab(self):
        html = self.pages["projects.html"]
        for project in load("projects"):
            for item in [project, *project.get("parts", [])]:
                for url in [item["url"], *(link["url"] for link in item.get("links", []))]:
                    for tag in re.findall(r'<a [^>]*href="' + re.escape(url) + '"[^>]*>', html):
                        self.assertIn('target="_blank"', tag, url)
                        self.assertIn('rel="noopener"', tag, url)
        intro = re.search(r"Find more of my code on (<a [^>]*>)", html).group(1)
        self.assertIn('target="_blank"', intro)
        self.assertIn('rel="noopener"', intro)

    def test_no_phone_number_is_published(self):
        for name, html in self.pages.items():
            self.assertNotRegex(html, r"\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}", name)

    def test_banner_never_reaches_the_public_site(self):
        for name, html in self.pages.items():
            self.assertNotIn('class="banner"', html, name)

    def test_render_rewrites_point_at_built_pages(self):
        config = (ROOT / "render.yaml").read_text(encoding="utf-8")
        for destination in re.findall(r"destination: (/\S+\.html)", config):
            self.assertTrue((self.out / destination.lstrip("/")).is_file(), destination)
        for page in self.pages:
            if page not in ("index.html", "404.html", "education.html"):
                self.assertIn(f"source: /{page[:-5]}\n", config, f"{page} has no address on Render")

    def test_pages_fit_the_content_security_policy(self):
        # render.yaml allows only the site's own files: no scripts, inline styles or outside requests
        for name, html in self.pages.items():
            self.assertNotRegex(html, r"<script|\sstyle=|<style|\son[a-z]+=", name)
            self.assertNotRegex(html, r'(?:src|href)="//|<link[^>]+href="https?:', name)

    def test_banner_shows_when_run_locally(self):
        app.config["LOCAL_BANNER"] = "UAT: test environment"
        self.addCleanup(app.config.update, LOCAL_BANNER=None)
        self.assertIn('class="banner"', app.test_client().get("/").text)



class YearsOfExperience(unittest.TestCase):
    """The home page counts years since June 2020, always rounded up."""

    def test_rounds_up(self):
        from datetime import date
        start = date(2020, 6, 1)
        self.assertEqual(years_of_experience(start, date(2024, 6, 1)), 4)   # exactly 4 years
        self.assertEqual(years_of_experience(start, date(2024, 6, 2)), 5)   # 4 years and a day
        self.assertEqual(years_of_experience(start, date(2024, 7, 1)), 5)   # 4 years and a month
        self.assertEqual(years_of_experience(start, date(2025, 5, 31)), 5)
        self.assertEqual(years_of_experience(start, date(2020, 12, 1)), 1)

    def test_home_page_shows_it(self):
        from datetime import date
        page = app.test_client().get("/").get_data(as_text=True)
        self.assertIn(f"{years_of_experience(CAREER_START, date.today())} years of experience", page)


if __name__ == "__main__":
    unittest.main()


class HomeFollowsExperience(unittest.TestCase):
    def test_home_shows_the_newest_job(self):
        import json
        from app import app
        jobs = json.loads((Path(__file__).resolve().parent.parent / "content" / "experience.json").read_text("utf-8"))["jobs"]
        html = app.test_client().get("/").get_data(as_text=True)
        self.assertIn("<h2>Experience</h2>", html)
        for job in jobs:  # every job's title and company, as on the Experience page
            for text in (job["title"], job["company"].replace("&", "&amp;")):
                self.assertIn(text, html)



class Cooper(unittest.TestCase):
    def test_age_goes_up_on_his_birthday(self):
        from datetime import date
        from app import COOPER_BORN, age
        self.assertEqual(age(COOPER_BORN, date(2026, 11, 30)), 6)
        self.assertEqual(age(COOPER_BORN, date(2026, 12, 1)), 7)
        self.assertEqual(age(COOPER_BORN, date(2027, 6, 15)), 7)

    def test_page_and_corner(self):
        from datetime import date
        from app import COOPER_BORN, age, app
        client = app.test_client()
        page = client.get("/cooper").get_data(as_text=True)
        self.assertIn(f"This is my dog, Cooper! {age(COOPER_BORN, date.today())} year old Aussie.", page)
        self.assertIn('class="gallery"', page)
        self.assertIn('href="/cooper"', client.get("/projects").get_data(as_text=True))


class OpenToWork(unittest.TestCase):
    def test_current_job_means_employed(self):
        from datetime import date
        from app import employed
        today = date(2026, 12, 21)
        self.assertFalse(employed([{"end": "2026-12"}, {"end": "2022-06"}], today))
        self.assertTrue(employed([{"end": ""}], today))
        self.assertTrue(employed([{"end": "2027-03"}], today))

    def test_home_shows_one_status(self):
        from app import app
        html = app.test_client().get("/").get_data(as_text=True)
        self.assertEqual(html.count('class="open"'), 1)
