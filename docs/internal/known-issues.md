# Known Issues — aibot

Concrete defects and gaps found while writing this repository's documentation in
August 2026. **Nothing here was changed** — each one needs a code, configuration, or
licensing decision rather than a documentation one.

Ordered by severity. See [`docs/roadmap.md`](../roadmap.md) for the narrative version,
which also covers deliberate non-goals.


**14 open:** 3 high, 7 medium, 4 low.

## 1. Instruction following is graded by prompt-to-response similarity, which measures the opposite thing

**Severity:** High  
**Where:** `fine_tune_checker.py` lines 33-45

**What:**     similarity = util.cos_sim(prompt_embedding, resp_embedding)[0][0]
    if similarity > 0.8:   category = "Fully following"
    elif similarity > 0.4: category = "Partially following"
    else:                  category = "Not following"

Both embeddings come from `all-MiniLM-L6-v2`. The prompt is the instruction given to the model under test; the response is its answer. The other three entry points score this axis with a model call instead.

**Why it matters:** Cosine similarity between an instruction and an answer measures shared vocabulary and topic, not compliance. A response that restates the question and answers nothing scores near 1.0 and is reported as Fully following. A correct, well-written answer that uses different words -- which is what a good answer looks like -- scores below 0.5 and is reported as Partially following, or Not following if it is concise. The grading is not merely noisy; on the cases that matter it is close to inverted.

The thresholds make it worse by looking calibrated. 0.8 and 0.4 are the kind of numbers that suggest someone tuned them, and the score is printed alongside the verdict to two decimal places, so the output presents as a measurement. In practice almost everything lands in the 0.4-0.8 band and comes back Partially following, which reads as a considered middling judgement rather than as the tool having no signal.

**Suggested fix:** Replace it with the model call the other three scripts use -- the prompt text already exists in `fine_tune_checker_openai.py` and would need pointing at Ollama. If an embedding score is wanted for its own sake, keep it but label it Similarity and stop mapping it onto a following/not-following verdict.

## 2. The comparison reason is told to report spelling errors it is never given

**Severity:** High  
**Where:** `app.py` lines 171-177 and 259-286; same shape in `fine_tune_checker_openai.py`

**What:** The spell-check block is commented out, so `spell_checks` stays `[]` for the whole request. Lines 261 and 267 then look responses up in it:

    left_info = {
      "spelling": next((item for item in spell_checks if ...), {}),
      ...

which always yields `{}`. That dict is interpolated into `reason_prompt`, which instructs the model to *include if either response had spelling errors*.

**Why it matters:** The model is asked to comment on evidence that is structurally absent, in a prompt that asserts the evidence is present. What it produces is a fluent sentence about spelling grounded in an empty dict -- and the reason field is the part of the output a human actually reads, because it is the only prose in the results table.

The failure is invisible from the interface. `spell_checks` is not rendered anywhere in `templates/index.html`, so the empty array never appears; the only place it surfaces is as a fabricated clause inside a justification. Someone reading a comparison has no way to know that one of the four factors it cites was never measured.

**Suggested fix:** Either restore the spell check -- `pyenchant` is already in `requirements.txt` -- or drop spelling from `reason_prompt` and from `left_info`/`right_info`. Building the prompt from the checks that actually ran, rather than from a fixed sentence, would stop this recurring the next time a check is disabled.

## 3. Both API diagnostics fail against a valid key

**Severity:** High  
**Where:** `test_api_key.py` lines 24-26; `test_openai.py` lines 14-20

**What:** Both request `model="gpt-5-mini"` and pass `max_tokens` (5 and 10 respectively). The GPT-5 family does not accept `max_tokens` on Chat Completions -- it requires `max_completion_tokens` -- so the request is rejected before the key is exercised. `test_api_key.py` catches it in its broad `except Exception` and prints `Other error`; `test_openai.py` prints `OpenAI connection failed`.

**Why it matters:** These two scripts exist for exactly one purpose: to answer *is my key working* when something else has gone wrong. They currently answer no for every key, valid or not, and `test_api_key.py` follows its failure with three suggested causes -- wrong key, revoked key, missing billing -- none of which is the actual cause. A user follows that advice, regenerates a working key, and gets the same result.

Even with the parameter corrected, budgets of 5 and 10 tokens would be consumed entirely by reasoning tokens on a GPT-5 model, returning empty content. And neither script tests the model the applications use: `app.py` and both desktop variants call `gpt-3.5-turbo`, so a green diagnostic would not have established that an analysis works either.

**Suggested fix:** Point both at the same model the applications use, or read it from a shared constant so they cannot diverge again. Catching `openai.BadRequestError` separately from `AuthenticationError` would also stop a parameter error being reported as a key problem.

## 4. A LanguageTool server is started on every request and never closed

**Severity:** Medium  
**Where:** `app.py` line 147

**What:**     tool = language_tool_python.LanguageTool("en-AU")

is inside the `/analyze` handler. The constructor starts a local LanguageTool server subprocess. There is no `tool.close()`, no context manager, and no module-level instance -- the object goes out of scope at the end of the request with the process still running. The three desktop scripts construct theirs once per invocation, so this is specific to the web app.

**Why it matters:** Each analysis leaves a Java process behind holding a few hundred megabytes. Ten analyses in a session is several gigabytes of resident memory and a port allocated per server, and nothing reclaims any of it until the app is killed. On a long-lived process it eventually fails to start a new one, and the error surfaces as a grammar check that stopped working rather than as a resource problem.

It also makes the first request of every analysis slow for no reason -- server startup is seconds, paid again each time, for an object that is stateless and safe to share.

**Suggested fix:** Construct it once at module scope and reuse it. If per-request isolation is wanted, use `with language_tool_python.LanguageTool("en-AU") as tool:`, which closes it.

## 5. The few-shot examples are sorted best-first and then sliced worst-three

**Severity:** Medium  
**Where:** `app.py` line 337 and line 60

**What:** On write, `/provide_feedback` does:

    examples[category] = sorted(examples[category],
        key=lambda x: x.get("score", 0), reverse=True)[:10]

-- descending by score, keeping the best ten. On read, `get_openai_response_with_examples` does `for example in category_examples[-3:]`, which takes the *last* three of that descending list: the three lowest-scored examples kept.

**Why it matters:** The comment on that line says *Use last 3 examples*, which is what the code does and not what the sort was for. The whole point of scoring feedback and keeping the top ten is to prime the model with the best corrections; it is primed with the worst ones instead. Few-shot examples strongly shape output, so this actively steers `/analyze_improved` toward the responses the user rated lowest -- and it returns `improvement_note: This analysis used machine learning from your previous feedback!` while doing it.

Nothing surfaces the discrepancy, because both halves are individually reasonable. The bug lives entirely in the interaction between a sort direction in one function and a slice sign in another, 277 lines apart.

**Suggested fix:** Slice `[:3]` on read, or sort ascending on write -- not both. Either way the two lines should carry a comment naming the ordering they assume, since the coupling is invisible from each side.

## 6. The feedback loop the project is built around is unreachable from the interface

**Severity:** Medium  
**Where:** `templates/index.html`; `app.py` -> `/provide_feedback`, `/analyze_improved`

**What:** `templates/index.html` calls exactly two endpoints: `/analyze` and `/export_training_data`. `/provide_feedback` and `/analyze_improved` are not referenced anywhere in the repository, and there are no feedback controls in the page.

**Why it matters:** `feedback_training_data.jsonl` is written only by `/provide_feedback`, so it is never created. `/export_training_data` therefore always takes its file-missing branch and returns *No training data available yet* -- meaning the one feedback-related control the interface does have is wired to a button that cannot ever succeed.

This is the feature the repository is named for: the README describes generating few-shot examples and fine-tuning data from corrections. The server side is complete and works when posted to directly. Only the interface is missing, which makes it read as a shipped feature rather than an unfinished one.

**Suggested fix:** Add a per-result feedback control that posts to `/provide_feedback`. Until then, saying so in the interface would be cheaper than leaving a button that reports failure -- `docs/api.md` now documents the `curl` form as a stopgap.

## 7. The runtime data files are not gitignored, and CLAUDE.md says they are

**Severity:** Medium  
**Where:** `.gitignore`; `CLAUDE.md` -> Runtime Data Files

**What:** `CLAUDE.md` states: *These are generated at runtime and git-ignored:* `feedback_training_data.jsonl`, `few_shot_examples.json`. Neither name appears in `.gitignore`, which is otherwise a full stock Python template. Both are written into the working directory, which is the repository root.

**Why it matters:** The files contain the prompts and responses pasted into the tool, plus the user corrections. That is exactly the material someone would be reviewing under an NDA or an employment agreement, and it lands as an untracked file in the repository root with a document asserting it is ignored. The next `git add` that is not read carefully commits it.

The assertion is the harmful part rather than the omission. An agent or a person who checks `CLAUDE.md` before staging gets a wrong answer from the document whose job is to prevent that.

**Suggested fix:** Add both filenames to `.gitignore`. While there, note that the existing `.bandit/` entry has a trailing slash and so does not match the `.bandit` *file* that the security sweep left in this repository.

## 8. Two checks measure something narrower than their labels

**Severity:** Medium  
**Where:** `app.py` lines 192-211, duplicated in all three desktop scripts

**What:** Grammar keeps only matches whose message contains the literal `American English`:

    errors = [... for match in grammar_matches if "American English" in match.message]

Everything else LanguageTool found is discarded. American units is a substring test against a 12-word list:

    found_units = [u for u in american_units if u in resp.lower()]

Both results are surfaced under the headings *Grammar* and *American Units*.

**Why it matters:** The grammar filter means a response full of genuine grammatical errors comes back clean, under a column headed Grammar, which is a stronger claim than *no Americanisms found* and reads as a pass.

The unit check fires on substrings, so `inches` matches inside `pinches`, `tons` inside `tonsils`, `pounds` inside `compounds` and `miles` inside the name `Miles`. On ordinary prose that produces false positives at a rate that trains the reader to ignore the column -- which then hides the true positives it exists to catch.

**Suggested fix:** For units, match on word boundaries: `re.search(rf"\b{u}\b", resp, re.I)`. For grammar, either drop the filter and report what LanguageTool finds, or rename the column to Americanisms. Both changes belong in one shared module -- the code is currently duplicated four times.

## 9. Truthfulness is computed and never displayed in all three desktop scripts

**Severity:** Medium  
**Where:** `fine_tune_checker.py`, `fine_tune_checker_openai.py`, `fine_tune_checker_web.py`

**What:** Each builds `truthfulness_checks` with one model call per response, then reaches its display section -- which has blocks for evaluations, spelling and grammar, localisation, American units, conciseness and satisfaction comparisons, and none for truthfulness. `app.py` does render it.

**Why it matters:** A paid API call, or an Ollama generation, is made per response and thrown away. More to the point, truthfulness is listed as a headline capability in both READMEs and in `CLAUDE.md`, so a user of the desktop apps is looking for a result that is never going to appear and has no way to tell whether the check ran, failed silently, or found nothing worth reporting.

The same omission in three files that were copied from one another is a good illustration of the duplication problem -- one missing block, propagated twice.

**Suggested fix:** Add the display block, matching the conciseness one directly above it. Six lines in each file, or none once the four copies share a module.

## 10. requirements.txt is unpinned and is the union of four programs

**Severity:** Medium  
**Where:** `requirements.txt`

**What:** Seven lines, no version constraints of any kind: `flask`, `openai`, `language-tool-python`, `python-dotenv`, `sentence-transformers`, `pyenchant`, `ollama`. The web app imports the first four; `sentence-transformers` and `ollama` are used only by `fine_tune_checker.py`, and `pyenchant` only by two of the desktop scripts.

**Why it matters:** Unpinned means two installs a month apart can produce different libraries, so a behaviour change has no version to blame -- and the `openai` package in particular has made breaking changes to this exact call shape before.

The union is the more immediate cost. Someone who only wants the web app is made to install PyTorch, via `sentence-transformers`, and the Enchant C library, via `pyenchant`, which is the single most likely point of failure in a first install on Linux or macOS. Neither is needed to run `app.py`.

**Suggested fix:** Pin with `==`. Split the optional halves into `requirements-desktop.txt`, or into extras, so the web app installs in four packages and none of them need a compiler.

## 11. An unused pyenchant import makes a native dependency mandatory for nothing

**Severity:** Low  
**Where:** `fine_tune_checker_openai.py` line 3

**What:** `import enchant` is at the top of the file. Its only consumer, the spell-check block, is commented out, and there is no other reference to `enchant` or to `spell` in the file.

**Why it matters:** `pyenchant` wraps a C library that is not bundled on Linux or macOS, so this import is the most likely reason a first run of this script fails -- and it fails at import time, before the window opens, for a feature the file deliberately disabled. The error message names Enchant, which is not mentioned anywhere in the documentation for a script that does no spell checking.

**Suggested fix:** Delete the import. If the spell check is meant to come back, restoring the block would also resolve the fabricated-spelling-reason issue above.

## 12. The security fix branch has never been opened as a pull request

**Severity:** Low  
**Where:** branch `fix/flask-debug-off-by-default`; `app.py` line 433

**What:**     app.run(debug=True, host="127.0.0.1", port=5000)

The branch is one commit ahead of `main`, pushed months ago, with no pull request against it.

**Why it matters:** `debug=True` enables the Werkzeug debugger, which executes arbitrary Python typed into the browser on any unhandled exception. Bound to `127.0.0.1` it is only reachable locally, which is why this is Low rather than High -- but the default is one edited argument away from being remotely exploitable, and the person most likely to edit `host` is someone who wants to reach it from another machine and has no reason to look at the neighbouring argument.

The fix exists and is written. It is sitting on a branch nobody can merge through the UI because no pull request was ever opened.

**Suggested fix:** Open the pull request, or merge the branch directly. Reading the flag from an environment variable would make the safe default the one you get by doing nothing.

## 13. fine_tune_checker_web.py is a near-duplicate whose name describes another file

**Severity:** Low  
**Where:** `fine_tune_checker_web.py` vs `fine_tune_checker_openai.py`

**What:** The two files are 254 lines each and differ in three hunks: the spell check is live in `_web` and commented out in `_openai`; the comparison prompt in `_web` omits the response letters from its answer options; and the spelling/grammar message box is live in `_web`. Neither is a superset of the other. Despite the name, `_web` is a Tkinter desktop script -- the web application is `app.py`.

**Why it matters:** Anyone opening the repository has to read both files to find out which is current, and the answer is neither. The name actively misleads: `CLAUDE.md` describes it as a *web-oriented OpenAI checker*, which is the best available reading of a filename that does not match its contents.

It is Low because nothing breaks -- but it is the clearest symptom of the four-way duplication, and the cheapest one to resolve.

**Suggested fix:** Decide whether the spell check belongs, fold the answer into `fine_tune_checker_openai.py`, and delete this file. If it is being kept as a reference, rename it to say so.

## 14. export_training_data returns its error case with HTTP 200

**Severity:** Low  
**Where:** `app.py` lines 412-413

**What:**     if not os.path.exists(FEEDBACK_FILE):
        return jsonify({"error": "No training data available yet"})

No status code, so Flask sends 200. Every other error path in the file passes an explicit 400 or 500, and the success branch of this same function returns `success: true`, which this one omits.

**Why it matters:** A client checking `res.ok` -- which the page does for `/analyze` -- treats this as a successful response carrying no data. It happens to work today only because the export handler reads `data.message || data.error`, so a second consumer written to the same convention as the rest of the API would get it wrong.

**Suggested fix:** Return 404, and include `success: false` for consistency with the rest of the file.


---

## Also, across every repository

**`.bandit` is present on disk but untracked in git.** Verified in PyWorkout, treklogger,
skyscanner-cli, booking-cli, piggy, and aibot — the config file exists locally in each but
`git ls-files` does not know about it, so none of it reached GitHub.

The August 2026 security sweep therefore looks complete locally and landed nowhere. Worth
checking across all 44 repositories it covered.
