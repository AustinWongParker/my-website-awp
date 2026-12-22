# my-website-awp

My portfolio: [www.austinwongparker.com](https://www.austinwongparker.com)

It's a small Python and Flask app that gets built into plain HTML and CSS, so pages load fast and hosting is free. There is no JavaScript or tracking, and the font ([Figtree](https://github.com/erikdkennedy/figtree)) is served from the site itself.

## Run it

On Windows, run `start.bat` and open http://localhost:5000. It needs Python 3.12 or newer and installs Flask by itself the first time.

## Keeping Experience in step with LinkedIn

1. On LinkedIn: Settings > Data privacy > Get a copy of your data, tick Positions, and request it. LinkedIn emails a link.
2. Save the .zip somewhere outside this folder, then run:

   ```
   .venv\Scripts\python scripts\linkedin_sync.py C:\path\to\Basic_LinkedInDataExport.zip
   ```

   It lists what differs: changed dates or places, and jobs LinkedIn has that the site doesn't.
3. Run it again with `--apply` to update `content/experience.json`. Your summaries, stack lines and bullet points
   stay as they are. A new job gets LinkedIn's description as a starting summary for you to fill in.

## Cooper

- **Photos:** drop photos into `static/img/cooper/`. His page shows every .jpg, .png or .webp there, three across, in
  file-name order, up to 300.
- **Age:** worked out from his birthday (1 December 2019) whenever the site is built. A GitHub Action
  (`.github/workflows/scheduled-rebuild.yml`) rebuilds the site each 1 December, and each 2 June for the
  home page's years of experience (counted from June 2020, rounded up). It needs one secret in GitHub,
  `RENDER_DEPLOY_HOOK`, holding the deploy hook URL from Render's Settings page.

## How it's laid out

| Path | What's in it |
|---|---|
| `content/` | The text: projects, experience, and contact links. Most updates only touch this. |
| `templates/` | The page layouts |
| `static/` | Styles and images |
| `app.py` | The Flask app |
| `build.py` | Turns the app into plain files in `_site/` |
| `tests/` | Tests: `python -m unittest discover tests` |

To add a project, put a 144 by 144 icon in `static/img/` and add an entry to `content/projects.json`.

It's hosted on [Render](https://render.com) as a static site, set up by `render.yaml`. Every push to `master` runs the tests, builds the site, and publishes it.
