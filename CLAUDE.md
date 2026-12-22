# my-website-awp

Austin Wong-Parker's portfolio for hiring managers: a small Flask app that `build.py` turns into static pages.

| Folder | What's in it |
|---|---|
| `content/` | The text of the site: projects, experience, contact links |
| `templates/` | The page layouts |
| `static/` | Styles and images |
| `tests/` | Tests |

- Start: `start.bat` (production, port 5000) or `uat.bat` (UAT, port 5001). Set `PORT` to change it. The first run installs Flask into `.venv`.
- Build: `.venv/Scripts/python build.py` writes the public site to `_site/`.
- Test: `.venv/Scripts/python -m unittest discover tests` (no network needed)
- LinkedIn: `.venv/Scripts/python scripts/linkedin_sync.py <export .zip>` shows how Experience differs from the
  user's LinkedIn data export; `--apply` updates `content/experience.json`. Never commit the export.
- Project icons may be the real marks: the WoW potion, Discord and CurseForge logos, saved in `static/img/`. Employer logos (from each company's LinkedIn page,
  saved in `static/img/logos/`) appear only on the Experience page.
- The site has no JavaScript or outside requests. Keep it that way unless the user asks.

## Environments

Every change goes to `UAT` first, then to production. Nothing skips UAT, fixes included.

| Branch | Purpose | Folder | Address |
|---|---|---|---|
| `UAT` | Testing: all changes and fixes land here first | `../my-website-awp-uat` | http://localhost:5001 (`uat.bat`) |
| `master` | Production: the version people rely on | `my-website-awp` | https://www.austinwongparker.com, local copy http://localhost:5000 (`start.bat`) |

Releases only ever fast-forward, so production runs the exact commit tested on UAT.

The repository is public. Never commit keys, phone numbers, transcripts or resume PDFs.
Pushing `master` publishes the site on Render (`render.yaml`). The domain's DNS is on Squarespace.
A new page needs a rewrite in `render.yaml`; the tests check for it.

## Team workflow

Sessions play one of two roles. To tell which, compare `git rev-parse --git-dir` with
`git rev-parse --git-common-dir`: the same means leader, different means worker.
The UAT folder is for running that branch, not for workers to work in.

### Leader (the session in the main folder)

The main folder stays on `master`. Work on `UAT` with `git -C <UAT folder>`.

1. Split the user's request into tasks and list the files each will touch.
2. Do small fixes yourself, directly on `UAT`, when no worker is using those files. Give workers the tasks big enough
   to be worth their own session.
3. Run workers in parallel only if their files don't overlap. Queue the rest until the earlier one is on `UAT`.
4. Start one session per task, each in its own worktree cut from `UAT` (`source_branch: "UAT"`). Never share a checkout.
   The brief names the goal, the files it may edit, and what done looks like. If sessions can't be started, use
   subagents with their own worktree, and have each run `git merge UAT` first.
5. When a worker reports, read its diff and check the result yourself. Then merge one branch at a time into `UAT` with
   `git merge --no-ff <branch>` and run the tests after each merge. Push `UAT` if there is a remote.
   The user has approved this for tasks they asked for. Ask first if the result differs from the request, or if it
   deletes a feature.
6. If a merge conflicts, run `git merge --abort` and have the worker update its branch from `UAT`.
   If tests fail after a merge, undo it with `git revert -m 1 <merge commit>`.
7. Tell the user what is on `UAT` to try, what to check, and what is still running.

### Releasing

1. **Check UAT** when the user says it's ready: no half-finished work is on `UAT` (revert it first), the tests pass, and
   it runs without errors. Report the results. Fix problems on `UAT` and check again.
2. **UAT to production**, only when the user approves that release: run `git merge --ff-only UAT` in the main folder,
   push `master` if there is a remote, restart what needs it, and check it.
3. **If production breaks**, tell the user and offer to revert the release on `master`. After a revert, merge
   `master` back into `UAT` so the branches can fast-forward again.

Approval for one step or release does not cover the next one.

### Going online

Before the first public release, start a worker for a security review: keys out of the code, checked input, limits on
how often visitors can use paid or limited services, and private files unreachable. Costs, accounts, domains and the
release itself need the user's approval. The user types passwords, keys and card details themselves.

### Worker (a session in a worktree)

1. Edit only the files in your brief. If you need another file, tell the leader before touching it.
2. Never edit the main or UAT folders, or commit to or merge into those branches.
3. Keep changes small: no reformatting or cleanup outside the task.
4. When finished, commit, run `git merge UAT`, and resolve any conflict on your branch, keeping both sides' intent.
   Then run the tests and try the change.
5. Report the branch name, the files changed, the test results, and anything left undone.

Only the leader pushes, and only as described above. Nobody rewrites history on the two permanent branches or
force-deletes unmerged branches.
