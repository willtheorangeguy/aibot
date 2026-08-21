# aibot — Roadmap

What is missing, what is known to be wrong, and what is deliberately not being done. The
actionable defect list with severities is
[`internal/known-issues.md`](./internal/known-issues.md); this page is the narrative.

## Known limitations

**The checks are narrower than their labels.** Grammar reports only Americanisms;
American units matches substrings, so `pounds` fires inside `compounds`; localisation
returns free-form text because the prompt asks for two numbers without a format.
[`usage.md`](./usage.md) sets out what each one really measures. Every one of these is
fixable in a few lines — the reason to record rather than fix them is that changing what a
check measures changes what past results meant.

**One of the four entry points grades by a method that does not measure what it claims.**
`fine_tune_checker.py` scores instruction following as cosine similarity between the
prompt embedding and the response embedding. That measures shared vocabulary. An answer
that restates the question scores near 1.0 and is called "Fully following"; a good answer
in different words scores below 0.5 and is called "Partially following". Its numbers are
not comparable with those of the other three scripts.

**Truthfulness is computed and discarded in three of four.** All three desktop scripts
make the model call and then have no display block for the result.

**A LanguageTool server leaks per request.** `app.py` constructs one inside the handler
and never closes it.

**The feedback loop has no interface.** `/provide_feedback` is the mechanism the project
is named for, and nothing calls it. The export button consequently reports "no training
data" forever.

## Four copies of one pipeline

The largest structural problem. `app.py` and the three desktop scripts each contain their
own copy of the evaluation logic, and they have drifted: two have spell checking, two do
not; three use OpenAI and one uses Ollama; one uses embeddings and three use a model call.
Two of them, `fine_tune_checker_openai.py` and `fine_tune_checker_web.py`, differ by three
hunks, and neither is a superset of the other.

The obvious move is a shared `checks.py` holding the prompts, the unit list, the grammar
filter and the helpers, with the four entry points reduced to interface code. That is a
real refactor, not a tidy-up — it forces a decision, per check, about which of the
divergent versions is correct.

Retiring `fine_tune_checker_web.py` would be a good first step: nothing references it, and
its only distinguishing features are a spell check the OpenAI variant deliberately
disabled and a comparison prompt that omits the response letters.

## Not planned

**Concurrency.** One analysis at a time on the Flask development server is fine for one
local user. Making it a service would mean a real WSGI server, a queue for the ten-plus
calls per analysis, and rate-limit handling — a different project.

**Authentication.** It binds to `127.0.0.1` and assumes a single trusted user.

**A test suite.** The evaluation is mostly model calls, so unit tests would cover the
plumbing rather than the thing that can be wrong. The deterministic checks — units and the
grammar filter — are the part worth testing, and would be the place to start if this ever
gets tests.

## Would need doing first

- Pin the dependencies. `requirements.txt` has no version constraints, so behaviour is not
  reproducible between installs.
- Add `few_shot_examples.json` and `feedback_training_data.jsonl` to `.gitignore`. They
  contain whatever text you pasted in, and `CLAUDE.md` already believes they are ignored.
- Merge or close `fix/flask-debug-off-by-default`, which turns off the debugger by
  default and has been sitting unopened.
- Ship a `.env.example`. The old README told people to copy one that does not exist, and
  the code still special-cases its placeholder string.
