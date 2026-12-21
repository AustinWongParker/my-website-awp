# my-website-awp

My portfolio: [www.austinwongparker.com](https://www.austinwongparker.com)

It's a small Python and Flask app that gets built into plain HTML and CSS, so pages load fast and hosting is free. There is no JavaScript or tracking, and the font ([Figtree](https://github.com/erikdkennedy/figtree)) is served from the site itself.

## Run it

On Windows, run `start.bat` and open http://localhost:5000. It needs Python 3.12 or newer and installs Flask by itself the first time.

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
