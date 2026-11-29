# Evals — when the brief says `Evals: on`

An eval puts a written example to the application for real and checks what comes back. A test cannot: it uses a stand-in for the model.

## In the brief

- **hard** — a rule decides (a phrase is or is not there, a pattern, a field, a refusal, a tool chosen). It can block. **judged** — a second model scores the answer 1 to 5 against a rubric. It never blocks, whatever the score; it is shown to the owner, who accepts or rejects it at S6. A behaviour only judged is one the owner accepts by reading.
- Prefer hard. Split a behaviour: the rule part hard, the rest judged.
- One line per eval: the case it checks, its slice, what passes or what 5, 3 and 1 look like. Few, each earning its place: every case runs three times per review, a judged one at two calls each.
- A behaviour shown only some of the time fails a hard eval. That is the point: make it dependable or change the promise.
- The eval files have rows in `What changes where` (`evals/run.py`, `evals/task.py`, `evals/cases.jsonl`, the test, `evals/checks.py` if used, each when new) and lines in the budget. `growth.py` leaves out, in a new file whose first line is the template's, the lines equal to the template's (as often as they stand there); estimate the rest. Set-up, when the `Eval command` row of `SDD/OBSERVABILITY.md` is missing, blank or `—`, belongs to the first slice with an eval.

## Building

In the first slice that carries an eval, set up; in every slice that carries one, **write its cases before changing a prompt.**

**Set-up, once per application.** Templates are in `FLOW/templates/evals/python/`; render, do not copy by memory.

| Template | Becomes | Fill in |
|---|---|---|
| `run.py.template` | `evals/run.py` | `@@ROOT@@`: `HERE.parent`. `@@ENV_FILE@@`: an expression for the env file `SDD/OBSERVABILITY.md` names (`ROOT / ".env"`) or `None`. `@@EVAL_COMMAND@@`, in three places. **Nothing else** |
| `task.py.template` | `evals/task.py` | `@@IMPORTS@@`, `@@MODELS@@`, `@@ANSWER@@`, `@@JUDGE@@` |
| `test_eval_checks.py.template` | one file in the test directory | `@@ROOT@@` from that file (`Path(__file__).resolve().parent.parent`); `@@EVAL_COMMAND@@` |

- `answer()` makes a real model call through the application's own code — the entry point or the function it calls; it never rebuilds the request. A refusal the application gives on purpose is an output. A model not reached raises `Unavailable` with exactly one of: `model unreachable`, `key rejected`, `rate limited`, `timed out`, `not set up`. `judge()` is one call to the judge model: the application's own unless a setting names another. `models()` names both.
- The eval command is `evals/run.py` run as this application runs Python, from the repository root; write it into the `Eval command` row (add a missing row).
- **Left half done** by an earlier session: render only missing files, overwrite none, and fill a missing, blank or `—` row once the self-check passes.

**Cases,** one JSON object a line in `evals/cases.jsonl`:

```json
{"eval": "EVAL-003", "case": 1, "kind": "hard", "requirement": "BRIEF-007 C3", "input": {"question": "…"}, "check": {"contains": ["312"], "lacks": ["12 hours"]}, "known_bad": ["The river is long."], "known_good": ["The river, by the survey, is 312 km long."]}
{"eval": "EVAL-004", "case": 1, "kind": "judged", "requirement": "BRIEF-007 C4", "input": {"question": "…"}, "rubric": "5: … 3: … 1: …"}
```

- `E1` becomes the next unused `EVAL-NNN` in that file (at least three digits), its cases numbered 1, 2, …; write the mapping in `progress.md`. Optional `"trace"`: the trace ID of the marked answer it comes from.
- `check` parts, all must hold: `contains`, `lacks` (phrases, capitals ignored), `matches` (regular expressions), `fn` (a function in `evals/checks.py`, given output and case).
- Inputs are invented, never a real user's text, and not answerable without the behaviour (a made-up fact, not a known one). Expected outcomes come from the brief, never from what the application said.
- Every hard case has a `known_bad` (the likeliest wrong answer included) and a `known_good` phrased as a model would.
- Never weaken a case, its check, rubric or input, or move it from hard to judged, to pass it. Never teach the application a case. A check that rejects a correct answer is fixed in the check: that answer joins `known_good`, every `known_bad` stays rejected, and the line goes under `## Test changes`. A behaviour the brief drops takes its cases with it, recorded the same way.

`<eval command> --self-test` checks the cases against their own examples with no model call. It passes before any model call, and the rendered test keeps it green.

## The runs

- **Your own,** while building: `--out` to a file outside the repository, at most three in one piece of work, ten minutes each (a run stopped there has no result).
- **The run of record,** before each review whose scope touches the model (the end review included), after the suite is green, and again after a fix that touches the model, before the check: `<eval command> --out RECORDS/evals-<n>.md --experiment BRIEF-[###]-<slice>-<n> --dataset BRIEF-[###]` (sent to Opik; a failed upload changes nothing). Codex never makes it. Give the reviewer the results path and the last printed line. `Verified:` names `evals` only for a run on that tree.

| Exit | `Result:` | What to do |
|---|---|---|
| 0 | `PASS` | go on |
| 1 | `FAIL` — a hard case failed | below |
| 2 | `UNAVAILABLE` — no model | run once more; again: no review is made → S4 ("not finished"), `retry` (set-up if needed, then review), `cut`, `stop`. The same after fixes, before the check. A run made because S6 was rejected: no S4; S6 with its own choices, and the check goes without it |
| 2 | `UNSOUND`, `BROKEN` — cases, checks, task or run | fix once and run again; still: the same S4 |

**A failed hard case** is a finding even if the reviewer does not write one. Read the output first: if it is right, the check is at fault (above). **HIGH** when the wrong answer is a wrong fact stated as true or breaks a security rule; fixed as any HIGH, and still open after the check → S4. **Otherwise** it is fixed once; still failing, it is named first at the pause, or in the close-out report after the end review. Say whether it never passed or passed in some runs.

A `Result:` line that counts replaced secrets is a defect, HIGH: the application put a secret in an answer, or a case holds one.

At S3 `Evals:` says the hard result and, for judged cases, the lowest score (0 to 1, as the run prints it), runs with no score, and the path.

## S6 — sign-off, only with judged cases

Before close-out, whatever the slice count, on the latest run of record for this code:

> Scores (0 to 1), lowest first, a missing one said: … Answers at [path]. Reply `accept`, or what is wrong.

Model unreachable twice, so there is no run for this code: `retry` or `accept unmeasured`. `accept` (or `accept unmeasured`) goes under `Accepted faults and sign-offs` with the evals and scores. **A wrong answer,** in this order: one fix; suite; one new run of record; one check of the fix, reading it; then close-out from its start (affected `Try it`, S4, S5, green) with that run, and S6 again. No score accepts or refuses anything by itself. Then close-out goes on.

## For the reviewer

Never make an eval run; `--self-test` is fine. Read the results document, its `.json` and the last line given to you; given `eval run unavailable`, skip what needs them.

- Every case in scope (this slice's and earlier ones; all, in the end review) has a row; a hard one passed. A hard case that failed is a product finding: HIGH for a wrong fact or a broken security rule, else MEDIUM; say never passed or `k of 3`. If the failed output is right, it is a check defect: say which answer to accept; rate by the table. A judged case needs a score on each run; a score is never a finding.
- The cases in `evals/cases.jsonl` are the brief's `E` lines: same behaviour, kind and rubric; `requirement` names the brief's case. A check that asks less, a missing case, or one added that the brief does not have: product, MEDIUM. Compared with the base, any case removed or made easier (in `checks.py` too) without a `Test changes` line whose brief line requires it: test, HIGH.
- A passed output that breaks the behaviour: product, by the table. Examples that prove little: LOW.
- `evals/run.py` is `FLOW/templates/evals/python/run.py.template` with its three placeholders filled, nothing else: otherwise HIGH, resolved by restoring it. `evals/task.py` calls the application's own code, puts no stand-in for the model, and raises `Unavailable` rather than returning text: otherwise HIGH.
- A case's distinctive phrases in the application's code or prompts (taught a case): HIGH. A replaced secret: HIGH.
- The rendered test is in the test directory and passes; the `Eval command` row holds the command: otherwise MEDIUM.
