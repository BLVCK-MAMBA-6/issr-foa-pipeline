# Publish the first GitHub version

The preparation helper creates a fresh sibling folder from an explicit file
allowlist. Your working directory, `.venv`, local run outputs, downloaded ZIPs,
patches and any existing Git history remain in the original folder. The new
copy includes code, tests, curated examples, frozen benchmark data/reports,
documentation and GitHub Actions configuration.

## Prepare the copy

In the original `issr-foa-pipeline` folder:

```powershell
.\.venv\Scripts\python.exe tools/prepare_publish.py
```

The default destination is `../issr-foa-pipeline-publish`. If it already exists,
the helper stops; use a different `--out_dir` rather than overwriting it.
Move into the new folder and verify it using the original environment:

```powershell
Set-Location ..\issr-foa-pipeline-publish
..\issr-foa-pipeline\.venv\Scripts\python.exe -m pytest -q
..\issr-foa-pipeline\.venv\Scripts\python.exe eval/evaluate.py --out_dir eval/results
```

These relative interpreter commands assume the default original/publish folder
names. Alternatively, install the six allowed dependencies in a new environment
inside the publish folder as described in README.md.

## Create an empty remote

Open https://github.com/new while signed in to your account. Use repository
name `issr-foa-pipeline`, choose visibility, and use this description:

> Deterministic Grants.gov and NSF funding-opportunity parser with evidence-backed taxonomy tagging and an offline benchmark.

Leave README, .gitignore and license initialization unchecked so the remote is
empty. Copy its HTTPS URL after creation. These instructions do not select a
license; choose an appropriate license separately if you want to grant reuse
rights for your code.

## Commit and push from the publish folder

Run commands separately, checking each succeeds:

```powershell
git init -b main
git add .
git status --short
git diff --cached --stat
git commit -m "Add deterministic FOA pipeline and provisional benchmark"
```

If Git asks for author identity, set your own name and verified GitHub email
with `git config user.name` and `git config user.email`, then repeat the commit.
Do not copy another contributor's identity.

Then paste the exact URL of the empty repository you created:

```powershell
$repoUrl = Read-Host "Paste your new repository's HTTPS URL"
git remote add origin $repoUrl
git remote -v
git push -u origin main
git tag -a v1.0-screening-complete -m "Functional screening pipeline; provisional benchmark labels documented"
git push origin v1.0-screening-complete
```

Use Git's normal sign-in flow if prompted. The helper does not handle passwords
or tokens. If the push fails, retain the message rather than forcing a push.

## Check the published result

On GitHub, confirm README.md and the evaluation reports are visible. The
Actions workflow is configured to run tests and offline evaluation on Ubuntu
and Windows using Python 3.12; inspect its actual result after pushing. A local
pass is not a claim that remote CI has already run.

The completion tag identifies this version of the software. Label review is
still pending: report the initial scores as provisional assistant-labelled
measurements and preserve that status in proposal or portfolio descriptions.
