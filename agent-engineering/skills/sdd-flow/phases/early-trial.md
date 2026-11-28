# Phase: Early trial — before any code is built

Read when Step 4 is reached (`phases/planning.md` → Route to Step 4) and the approved brief's `## Early trial` names a trial. A section that starts with `None`, or a brief without the section: nothing here applies, no marker is written, go on to 4a (per-slice: 4a.0).

The brief names the one assumption the feature depends on that nobody has tried, and how to try it. The trial runs first, so a wrong assumption stops the flow before code is built around it. The owner approved its calls, their number, and what counts as passing with the brief.

It is owed when, after the latest `## Planning - Accepted`, there is no `## Early Trial - PASSED` or `## Early Trial - ACCEPTED` line and none of `## Feature - Implementing`, `## Re-plan Preparation - Started`, or a `## Slice ` marker. It runs before all three, in both delivery modes.

## Run it

First append `## Early Trial - Started (<TRIAL_DIR>; judge: <no | yes>)` to `progress.md`, so a resumed session finds this attempt and no other. Then spawn an **`agent-engineering:sdd-workhorse`** subagent **with the per-spawn model override `opus`** (Safety-Net Rule, a fresh counter file, `implementation-compact.md`):
- **Body:** `bodies/early-trial.md`
- **Inputs:** **BRIEF** with its approved revision, the spec, **SPEC_READING** (`SKILL_ROOT/references/spec-reading.md`), and **TRIAL_DIR** = `SDD/.records/trial/[###]-[feature-name]/[YYYY-MM-DD_HH-MM-SS]/` — a new folder per attempt; an attempt that was interrupted, or that the owner ran by hand, keeps its folder. After the owner's run the prompt carries the line `JUDGE ONLY`. On a retry also the previous attempt's TRIAL_DIR and the owner's reply **verbatim**.
- **Output:** `TRIAL_DIR/TRIAL.md`, whose first line is `PASSED`, `FAILED`, or `NOT RUN` — the **TRIAL** path.

Read that first line and append `## Early Trial - <PASSED | FAILED | NOT RUN> (<TRIAL>)` to `progress.md`. A missing file or another first line is a failed spawn (Error Handling).

- **`PASSED`** → 4a (per-slice: 4a.0). Pass **TRIAL** to every implementation spawn: what worked there — a prompt's wording, a call's options — is where the implementer starts.
- **`FAILED` or `NOT RUN`** → append this block, show it with the trial's `## Result` and `## Suggestion`, and STOP:

```markdown
## Awaiting Early Trial

Trial: <TRIAL>
Result: <FAILED | NOT RUN> — <its one-line reason>
```

> **The early trial [did not pass | could not be run from here]. Nothing has been built.**
> What it tried: [the brief's assumption]. Passing meant: [the brief's line]. What happened: [`## Result`].
> [`NOT RUN`: Run this from the repository root, then reply `done`: [the command `## Suggestion` gives]]
> [`FAILED`: Suggested: [`## Suggestion`]]
> Reply `retry` (with what to change), `re-plan` (with what you want changed), `go on` to build anyway, or `stop`.

Act on the reply:

- **`done`** (after a `NOT RUN`) or **`retry …`** → append `## Early Trial - Retry Requested (judge: <yes on done | no>; TRIAL_DIR: <the same one on done | a new one>; previous: <the TRIAL the block names>)`, with the reply verbatim beneath it, and run it as that line says. On `done` the body makes no call: it judges the results the owner's run left. A retry makes at most the calls the brief allows for one attempt.
- **`re-plan …`** → append `## Re-plan Requested` with the request and the TRIAL path, and run the re-plan (`phases/rare/replan.md`) with TRIAL in place of the slice review.
- **`go on`** → append `## Early Trial - ACCEPTED (<FAILED | NOT RUN>, <TRIAL>)`, pass TRIAL on as above, and go to 4a (4a.0).
- **`stop`** → leave the block latest and halt.
