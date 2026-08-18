# Known Issues — aibot

Concrete defects and gaps found while writing this repository's documentation in
August 2026. **Nothing here was changed** — each one needs a code, configuration, or
licensing decision rather than a documentation one.

Ordered by severity. See [`docs/roadmap.md`](../roadmap.md) for the narrative version,
which also covers deliberate non-goals.


**2 open:** 1 medium, 1 low.

## 1. Two competing READMEs

**Severity:** Medium  
**Where:** `README.md`, `README.new.md`

**What:** `README.md` documents only the OpenAI desktop checker and is stale — `CLAUDE.md` calls it "Legacy documentation". `README.new.md` is accurate and covers the Flask app and both desktop variants.

**Why it matters:** A visitor reads the wrong one first, since GitHub renders `README.md`.

**Suggested fix:** Replace `README.md` with the content of `README.new.md` and delete the latter.

## 2. The security fix branch has no open PR

**Severity:** Low  
**Where:** `fix/flask-debug-off-by-default`

**What:** One commit ahead of `main`, pushed, with no pull request.

**Why it matters:** A security fix — disabling Flask debug mode by default — is sitting unmerged.

**Suggested fix:** Open the PR, or merge it.


---

## Also, across every repository

**`.bandit` is present on disk but untracked in git.** Verified in PyWorkout, treklogger,
skyscanner-cli, booking-cli, piggy, and aibot — the config file exists locally in each but
`git ls-files` does not know about it, so none of it reached GitHub.

The August 2026 security sweep therefore looks complete locally and landed nowhere. Worth
checking across all 44 repositories it covered.
