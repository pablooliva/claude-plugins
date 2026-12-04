# Steps 1–3: ground, interview, brief, approval

## 1. Ground and interview

Take the number first: the next one free across `SDD/briefs`, `SDD/requirements` and `SDD/research`. `[name]` is a short slug (`a-z`, digits, `-`, at most 40 characters). Create `RECORDS` and `progress.md`, and delete the kept reviews of shipped briefs under `SDD/.records/core/` (only `REVIEW-*.md` in folders with no `progress.md`).

**Read:** the request; the code it touches and its neighbours (cite `path:line` for what the brief says about today); `SDD/UBIQUITOUS_LANGUAGE.md` (use its names), `SDD/adr/`, the tier plan, earlier briefs for the same area, `SDD/OBSERVABILITY.md` — each if present. From `CORE/../simplicity-challenge/references/tiers.md`: the whole file for tiered work, else its *Beyond the request* section. A bug fix: `CORE/when/bugfix.md`. A tier: `CORE/when/tiers.md`.

**Ask** one message of grouped questions: only what the request, the code and the records do not settle and that changes what is built. Each has a recommended answer with its one consequence, so "all recommendations" is a full reply. A change beyond the request is never a recommendation. Nothing open: say so and go on.

**Before you show the questions,** save a `draft` brief holding the request and the questions, and `progress.md` with `Brief: drafting` and `Next: await interview answers`. **On the reply,** write the answers into the draft before anything else.

## 2. The brief

`SDD/briefs/BRIEF-[###]-[name].md`, at most 120 lines and 9 KB (a bug fix's `Escape` not counted). Keep the headings, and the list and table shapes of `Growth budget` and `What changes where`, exactly: `growth.py` reads them. A section marked with a condition is left out when it does not hold.

```markdown
# BRIEF-[###]-[name]
Flow: sdd-core. Date: [date]. Revision: [N]. Status: draft | approved [date] | shipped [date]. Tier: [N of SDD/flow/TIERS-….md | none].
Tests: `[whole-suite command]`. Checks: `[lint, type and build commands the application has, or none]`. Evals: on | off. Tracing: on | off. Trial: [none | pending | passed | accepted by you, date].
Risk: ordinary | risky — [what a mistake would touch]. Codex on the brief: [not run | N findings: what changed; what was declined and why]

# Part 1 — for you
## What you will be able to do
- [outcome, in your terms]
## Decisions
- [decision] — instead of [what was rejected], because [reason]. If wrong: [cheap | costly, and what undoing it takes]
  [your words quoted where you decided; "settled by me" otherwise]
## States                                                                    [only when something moves through lasting states]
- [the thing], held in [column, field, file]: [each state this change touches, or moves into or out of]. Starts as [state]; ends as [states]
- Allowed: [state → state, when what happens] (C4)
- Never: [state → state], because [reason] (F3)
## Left out
- [item, or waiting harvest file] — [for later: tier N | not at all] — [what happens if someone reaches it now]
## Beyond the request
- B1: [input that works today: what it does now → what it would do] — off | opted in [date]          [or "none"]
## Growth budget
- Source lines added: ~[N]
- Test lines added: ~[N]
- New files: [N]
- Not source: `[data file]`                                                                          [only if needed]
## You must decide
- Q1: [question] — (a) … (b) … — recommended: (a), because [consequence]                             [or "nothing"]

# Part 2 — for the builder
## Named cases
- C1 [slice 1]: given [input or state], when [action], then [exact outcome]
## Failure cases
- F1 [slice 1]: [bad input, missing file, refused call, interrupted write] → [what the user sees; what must be unchanged]
## Security rules                                                                                     [risky only]
- S1 [slice 1]: [who may do what | what is refused | what may be read, recorded or shown]
## Evals                                                             [only with Evals: on]
- E1 (C3) [slice 2], hard | judged: [behaviour]; passes when [rule] | 5 is …, 3 is …, 1 is …
## Calls to trace                                                    [only with Tracing: on]
- [new entry point: at most N model calls in one request]; [new model call or external call]
## Builds on
- `[path:line]` — [module, helper or fixture this extends]
## What changes where
| Path (each new file by its own path) | New or changed | Lines added | What changes; for a new file, why no existing one can hold it |
|---|---|---|---|
| `src/…` | changed | 40 | … |
## Early trial
- [assumption nobody has tried]; run [what, on what input]; at most [N] calls, cost [~]; passes when [check]   [or "None — why"]
## Slices
### 1. [name] — cases C1, C2, F1, S1
Try it: [steps]. You should see: [result].
## Accepted faults and sign-offs
- [what you accepted, date]                                                                         [added as they happen]
## Decision records to write
- [title] — alternatives and why they lost; consequences                                             [or "none"]
## Escape                                                                                             [bug fix only]
- Introduced by: … Missed by: … Class: … Severity: … Where: … Ledger id: … ; then the ledger lookup between its delimiters
```

- **Risky** when a mistake would touch authentication or authorization, secrets, personal or student data, payments, deletion or migration of stored data, an exposed network surface, an agent's tools or prompts that act on untrusted input, an effect outside the system that cannot be recalled (messages, publishing, calls that spend), a file the program writes, replaces or deletes at a path the user gives, or anything else expensive or hard to reverse. In doubt, risky. Risky work has `Security rules` — who may do what, what is refused, what may be read, recorded or shown — or one line saying why none.
- **Named cases** hold the exact outcome, with the value or text a test can assert. Whatever no case names gets no test.
- **Failure cases are asked for by kind.** For each input the change does not control — argument, environment variable, file or folder name, another tool's output, network reply, model answer, stored record — say what happens when it is **missing**, when it is **malformed**, and when it **names the same file as another input**, and what must stay unchanged. Also: a dependency that fails, work interrupted halfway.
- **States** when something the change adds or alters moves through named states that last (a status column, a queued job, an approval); a state or move added to an existing lifecycle counts, a single call or a report does not. Each allowed move is a named case; each forbidden move a failure case saying what the refusal does. Each has a slice.
- **Beyond the request:** every change to what already-working input does that was not asked for, off. Only `opt in B1` by name turns one on; no case, slice or budget serves one that is off.
- **Builds on** names what exists to extend. A new file needs its own row and reason. The two line estimates are the sums of the table's source and test rows; data files are not counted, nor, in a new file whose first line is a template's, the lines equal to that template's (as often as they stand there).
- **Slices:** each is usable on its own and fits one session: as a soft cue, about 600 added lines, tests included. Every C, F, S and E has one slice. The most uncertain goes first.
- **Early trial:** what the result depends on that nobody has tried for real — a model keeping to a prompt, an outside service, a library used in a new way, an unmeasured speed. The one whose failure would change the most; the cheapest real run that could show it wrong; a passing line anyone can apply. Nothing untried: `None — why`.
- **Tracing:** `on` when `SDD/OBSERVABILITY.md` exists. **Evals:** `on` when Tracing is on, the application is Python, and the change alters a model call, what a model is given, or what is done with its answer. Read `CORE/when/tracing.md` or `CORE/when/evals.md` (*In the brief*) to write their sections. A tier plan naming harvest files (`SDD/flow/HARVEST-*.md`): list them under `Left out` as waiting.

Set `Brief: at review`. **Risky: one Codex review** (`CORE/references/review.md` → *Running it*, *The brief*; output `brief-review.md`). Check each finding against the code; correct the draft; write the `Codex on the brief:` line. One counted run, no second check. A void run is repeated; failed twice, S1 says the brief is unreviewed. Ordinary work: `not run`. Then `Brief: ready r1`.

## 3. Approval — S1

Run `python3 FLOW/scripts/second-model-review.py resolve` (is there a Codex?) and `git status --porcelain --untracked-files=all`. Compare `SDD/OBSERVABILITY.md` with what this revision was written with (recorded when the draft was begun); different: revise first, as below. Set `Awaiting: S1 r<N>`; show:

> BRIEF-007 is ready: [three-line summary, path]. [Risky: Codex found N things; M changed. | Not reviewed: its runs failed. | Not reviewed: no Codex.] [No Codex, any risk: slices would stop unreviewed too.] Budget: ~S source, ~T test lines. To decide: Q1 … Off unless you name it: B1 … Uncommitted files to move first: … [Tracing installed and uncommitted: `git add <its exact paths>` and commit that first.] [Reminders.] Approving also allows local commits and the decision records listed. Reply `approve` [risky and unreviewed: `approve unreviewed`], answers, `opt in B1`, or changes.

**Reminders,** one line each, optional; never run, waited for or recorded:
- `/worth-building <brief>`
- `/simplicity-challenge <brief>` (it cannot mark which cuts touch your decisions)
- `/show-me`
- `/ai-agent-security-review <brief>`, when the work touches an agent's tools or prompts
- Before slice 1 only, with no `SDD/OBSERVABILITY.md`, the first that applies:
  (a) not Python, a model in the feature: *This application is written in [language], and tracing exists only for Python, so this build will not check what the model really answers.*
  (b) Python with something to trace today (a server, a scheduled job, a queue consumer, or a command that calls another system, a model included): *This application has no tracing, so a failed request can't be looked up afterwards. Run `/observability-init` before you approve if you want it; I look again when you approve.* With a model in the feature, also: *Without it, this build will not check what the model really answers.*
  (c) Python, nothing to trace yet, a model in the feature: *This build will not check what the model really answers; `/observability-init` can be run after it, once there is something to trace.*

**On the reply:**
- **Answers, changes, `opt in`, a cut:** record the reply, edit, `Revision: N+1`, show again. Your changes after the brief review are not sent to Codex again; say so. A cut behaviour moves to `Left out`.
- **`approve`** is refused while a question is open, and while files must move first (say which). A risky brief without its review needs `approve unreviewed`. An approval counts only for the revision it answered.
- **Before slice 1, on either approval, look for `SDD/OBSERVABILITY.md` again.** Changed since it was shown: do not approve. Gone → Evals and Tracing `off`, their sections removed. Newly there → `Tracing: on` with `Calls to trace` (`none` when nothing new is traced), and, with a model in the feature, `Evals: on` with its evals, their files in `What changes where` and the budget. New revision, `draft`, the record's presence saved as this revision's, `Awaiting: S1`, shown once more, not sent to Codex. Once slice 1 has started, both stay as approved.
- **Approved:** record the reply; `Status: approved [date]`; a bug fix: the escape line (`bugfix.md`); a tier: `sync --active` (`tiers.md`); commit exactly the brief, the tier plan and the ledger files (a round open: the brief alone) with trailer `approved r<N>`; write the feature base (before slice 1 only); delete `brief-review.md` and its prompt and log; `Next:` the trial, slice 1, or the saved gate.

After it, say in one line what comes next and that a slice starts best in a fresh session: `/sdd-core continue [###]`.
