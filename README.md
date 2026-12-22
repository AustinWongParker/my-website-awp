# my-website-awp

My portfolio: [www.austinwongparker.com](https://www.austinwongparker.com)

A small Python and Flask app that's built into plain HTML and CSS, so pages load fast and hosting is free. There's no
JavaScript, no tracking and no outside requests, and the font ([Figtree](https://github.com/erikdkennedy/figtree)) is
served from the site itself.

## What keeps it up to date by itself

I built the site to maintain itself: each fact on it comes from one place, and anything that changes over time is
worked out rather than typed in.

- **Years of experience.** The home page says "7 years of experience", counted from my first engineering job in June
  2020 and always rounded up. A scheduled GitHub Action rebuilds the site each 2 June, the day the number goes up, so
  it's never out of date and never needs editing.
- **Cooper's age.** My dog's page works out his age from his birthday, and the same scheduled job rebuilds the site on
  it each December.
- **Open to work.** The "Looking for new opportunities" line appears on its own when no job on the Experience page is
  current, and goes away when one is.
- **One source for work history.** Every job lives in a single file, `content/experience.json`. The Experience page
  and the home page's summary are both built from it, so they can't disagree.
- **LinkedIn sync.** A script reads LinkedIn's data export and reports where the site's work history differs: new
  jobs, changed dates or places. It can apply those changes while keeping the hand-written summaries and bullet points.
- **Photo gallery.** Cooper's page shows whatever photos are in his folder, so adding one is just adding a file.
- **A background made from my own code.** The home page's background is six panels of real code from my public
  repositories, drawn into an image with syntax highlighting by a script, so it can be redrawn whenever the code
  changes.

## How changes reach the site

- **Tested before it's published.** Every push to `master` runs the test suite, builds the site and publishes it on
  [Render](https://render.com). If a test fails, nothing is published.
- **A test environment first.** Changes land on a `UAT` branch, which shows a banner saying how many commits it's ahead
  of production. Production only ever fast-forwards to a commit that was already tested on UAT.
- **Tests for the things that break quietly:** every page builds, every internal link and image exists and has alt
  text, every page address is set up on the host, the home page matches the Experience page, years and ages round
  correctly, no phone number is ever published, and every page fits the security policy.
- **Security headers.** A strict Content Security Policy that only allows the site's own files, which works because
  the pages have no scripts or inline styles.

## How it's laid out

| Path | What's in it |
|---|---|
| `content/` | The text: projects, experience, and contact links |
| `templates/` | The page layouts |
| `static/` | Styles and images |
| `app.py` | The Flask app, including the date calculations |
| `build.py` | Turns the app into plain files |
| `scripts/` | The LinkedIn sync and the code-background generator |
| `tests/` | The test suite |
| `.github/workflows/` | The scheduled rebuilds |
| `render.yaml` | Hosting: build steps, page addresses and security headers |
