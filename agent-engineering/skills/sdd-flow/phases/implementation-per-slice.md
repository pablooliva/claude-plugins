# Phase: Implementation — per-slice mode

**Steps — read by section** (`SKILL.md` → State Machine). Every step reads this opening section and `## Who owns what on the slice path`, then its own:

| Step | Section heading |
|---|---|
| 4a.0 | `## Per-slice 4a.0 — Scaffold the implementation tracker` |
| 4a | `### Per-slice 4a — Implement slice` |
| 4b | `### Per-slice 4b — Per-slice code review` |
| 4c, and the stop `## Awaiting Slice Resolution` | `### Per-slice 4c — Address per-slice findings` |
| 4c.6 | `### Per-slice 4c.6 — Per-slice commit` |
| The pause | `### PAUSE (after every slice)` |
| After the last slice | `## End-of-feature cycle` |

Reached at Step 4 when the spec's `delivery_mode:` is `per-slice`. The whole-feature 4a–4j steps DO NOT run; the orchestrator iterates `SLICE-XXX` entries from the spec's `## Delivery Slices` section, executing the per-slice cycle for each in order, then runs the end-of-feature cycle once after the last slice lands.

Per-slice subagents carry the Safety-Net Rule + a fresh counter file + the `implementation-compact.md` compact body path. A review step run on the second model carries none of the three (`references/second-model-review.md` §3). Body paths are `SKILL_ROOT/bodies/<file>.md`, resolved absolute.

**Inputs and rules: `phases/implementation-inputs.md`, read with this file.** SECURITY, TEST_INTEGRITY, FIT, the tracing and evals inputs, the eval run of record, the LOW rule, and the fix rounds' body (`bodies/fix-round.md`) all come from there and apply to every slice spawn as below — and to the end-of-feature steps as that file says — but never to the 4a.0 scaffold spawn. Per slice:

- **SECURITY** goes to the implement spawn (4a). **TEST_INTEGRITY** goes to the implement spawn (4a), the slice review (4b), and every fix spawn (with `BASE`, the SPEC, and the IMPLEMENTATION-PLAN path). **FIT** and **SDD_ROOT** go to the slice review (4b) and every fix spawn. **STATE_MODEL** goes to the implement spawn (4a), the slice review (4b), and every fix spawn. **SEVERITY** goes to the slice review (4b).
- **Tracing and evals inputs** go to the implement (4a), review (4b), and fix (4c) spawns of every slice. Two paths differ for a slice: **TRACE_TREE** = `SDD/.records/reviews/TRACE-TREE-SLICE-XXX-[feature-name]-[YYYYMMDD].md`, and **EVAL_RESULTS** = `SDD/.records/reviews/EVAL-RESULTS-SLICE-XXX-[feature-name]-iter<N>-[YYYYMMDD].md` (one per review iteration, its `.json` beside it).
- **The eval run of record** (evals on) is made by the orchestrator before every 4b review, and at `SCOPE = FEATURE` before every review of the end-of-feature final check (4e.5).
- Tracing adds no slice state, marker, or stop. Evals add one marker and one stop, both the orchestrator's (table below), and at the end of the feature the sign-off stop at the commit checkpoint (4h) — only when the spec has a sign-off requirement.

---

## Who owns what on the slice path

Every slice state change, stop, and commit has one owner, named here. A slice body does what its row says and nothing else; what a row gives to the orchestrator, the orchestrator does at the step named — no body does it, and no body describes it as something the orchestrator "may" do.

| What | Owner | Step |
|---|---|---|
| The early trial, when the brief names one: `## Early Trial - …`; its stop: `## Awaiting Early Trial` | orchestrator | before 4a.0 (`phases/early-trial.md`) |
| Slice row `Not Started` → `In Progress`; `## Slice SLICE-XXX - In Progress` (with `Base commit:`); `## Slice SLICE-XXX - Implemented` | `bodies/slice-start.md` | 4a |
| Evals gate on: the eval run of record; `## Eval Run SLICE-XXX iter <N> - …`; the stop when the model cannot be reached: `## Awaiting Eval Run` | orchestrator | 4b, before the review |
| `## Review SLICE-XXX iter <N> - …`; the review's `Re-plan:` line; on a re-review, `## Whole Suite …` and `## Fix-Added …` above the marker | `bodies/slice-review.md` | 4b |
| `## Snapshot SLICE-XXX iter <k> - …` (before and after each fix round) | orchestrator | 4c |
| `## Fix SLICE-XXX iter <k> - Complete` | the fix subagent | 4c |
| The fix-loop stop: `## Awaiting Slice Resolution` | orchestrator | 4c |
| Slice row → `Complete`; the slice's commit; `## Slice SLICE-XXX - Committed` | orchestrator | 4c.6 |
| The slice pause (no halt block — it needs no answer) | orchestrator | after 4c.6 |
| A re-plan the user asks for at the pause or the early-trial stop: `## Re-plan Requested` | orchestrator | after 4c.6, or at that stop |
| After a re-plan: `## Re-plan Preparation - Started`; archiving the old slice table; moving the replaced plan's slice files to `superseded/<stamp>/`; `## Slices Superseded` | orchestrator | 4a.0 |
| Defect ledger: `ledger.py reviews` over each slice's review chain, then the code review and final-check chain, then `ledger.py close` on a bug fix's escape id | orchestrator | 4i, after the task-mirror sync, before the commit |

How a resumed session reads these markers: `phases/rare/resume.md` → Phase Detection Priority, per-slice cycle sub-steps.

The end-of-feature steps (4b–4j) are shared with whole-feature mode, and their markers and stops — `## Review FEATURE iter 0 - …` (written by the code review body, 4b), `## Final Check - …`, `## Eval Run FEATURE iter <k> - …` and `## Awaiting Eval Run` (evals gate on), `## Awaiting Final Check Resolution`, `## Awaiting Commit Approval` and `## Sign-off - …` (evals gate on, with a sign-off requirement), `## Implementation - Committed`, `## Feature - Done` — are owned as `phases/end-of-feature.md` states: all but the code review's marker by the orchestrator.

---

## Per-slice 4a.0 — Scaffold the implementation tracker (once per feature)

Before the first slice, if `progress.md` has no `## Feature - Implementing` line for this feature, append one with its `Base commit:` line, exactly as whole-feature 4a does (`phases/implementation-whole-feature.md` → 4a). It records the commit before SLICE-001; the end-of-feature steps take their `BASE` from it. A re-plan does not rewrite it.

**After a re-plan, clear the replaced plan away first** — before the table check below. It applies when the latest `## Awaiting Design Approval` block says `Re-plan: yes` and no `## Slices Superseded` line follows the latest `## Planning - Accepted`: follow `phases/rare/replan.md` → Clearing the replaced plan (4a.0).

Then check whether `SDD/implementation/IMPLEMENTATION-PLAN-[###]-[feature-name]-[YYYY-MM-DD].md` already exists with a `## Slice Progress` table (it will, when resuming). If absent, spawn ONE **`agent-engineering:sdd-workhorse`** subagent:
- **Body:** `bodies/implementation.md` — its `per-slice` branch is **scaffold-only**: create the tracker with the `## Slice Progress` table populated from the spec's `## Delivery Slices` (all rows `Not Started`), then return without implementing anything.
- **Inputs:** `SDD/requirements/SPEC-[###]-[feature-name].md`, `SDD/research/RESEARCH-[###]-[feature-name].md`, `progress.md`, **SPEC_READING**.
- **Output:** the IMPLEMENTATION-PLAN tracker at the path above (always named in the prompt — the body returns a failure without it); append `progress.md`.
- **After a re-plan** the live table is always absent at this point: give the scaffold a post-replan note in the prompt, and it writes a FRESH `## Slice Progress` table from the revised spec.

Without this scaffold, `bodies/slice-start.md` halts per FAIL-007 (missing `## Slice Progress` table).

---

## Per-slice cycle (runs once per `SLICE-XXX`, in order)

### Per-slice 4a — Implement slice
Spawn ONE **`agent-engineering:sdd-workhorse`** subagent **with the per-spawn model override `opus`** (strict — no bundling):
- **Body:** `bodies/slice-start.md` (for `SLICE-XXX`).
- **Which slice:** always name it in the prompt — never leave the body to pick. It is the first row after the last committed slice, in table order, that is not `Complete`. Pass `--resume SLICE-XXX` when that slice's row is already `In Progress` (a 4a that was interrupted): the body re-attaches and carries on from the working tree, without resetting the row or the base commit. There is no way to re-start a `Complete` slice — the body refuses; work on a finished slice goes into a later slice or a re-plan.
- **Inputs:** the active spec, **SPEC_READING** (the body reads the spec as it says, never whole), the IMPLEMENTATION-PLAN path, **SECURITY**, **HOSTILE_INPUT**, **TEST_INTEGRITY**, **BRIEF** (`SDD/requirements/DESIGN-[###]-[feature-name].md`, with its approved revision), **FIT** — the body's Step 10 follows FIT §5 — **STATE_MODEL**, and when there are any **OPEN_FINDINGS** and **TRIAL** (`phases/implementation-inputs.md`).
- **Outputs:** slice code + tests (each security rule the slice touches proven, body Step 11, under `## Security Proofs` in the IMPLEMENTATION-PLAN); a `## Slice SLICE-XXX - Implemented` entry in `progress.md`.
- **Tracing:** the **tracing inputs** (`phases/implementation-inputs.md`). With `tracing: on` the body's Step 11.5 applies: the implementer follows the tracing standard for what the slice adds and checks the slice's `Traced nodes:` against the trace run.
- **Evals:** the **evals inputs** (`phases/implementation-inputs.md`). With `evals: on` the body's Step 11.6 applies: the implementer builds the cases on the slice's `Evals:` line — rendering the eval run from EVAL_TEMPLATES when the application has none yet — and makes its own eval run.
- **Task:** Implement the slice end-to-end and prove the security rules it touches (body Steps 10–12). Bounded return: "Slice X delivered. Acceptance check `<test name>` passes."

### Per-slice 4b — Per-slice code review
By the cycle's **review route** (`references/second-model-review.md`) — on the Claude route, an **`agent-engineering:sdd-workhorse`** subagent — run `bodies/slice-review.md` for `SLICE-XXX`. **Mandatory per slice** — not deferred to end-of-feature. Pass the active spec and the IMPLEMENTATION-PLAN path — the body takes both from its prompt and returns a failure without them. Pass **BRIEF** (`SDD/requirements/DESIGN-[###]-[feature-name].md`, with its approved revision and tier) for the review's `## Design Brief Check`, **TIERS** when the spec carries `tier:` (the body's *Respect the Tier* rule), **TEST_INTEGRITY**, **FIT**, **STATE_MODEL**, **SEVERITY**, and **OPEN_FINDINGS** when there are any (`phases/implementation-inputs.md`). Pass `SCOPE = SLICE-XXX` and `ITER = N` — 0 after 4a, k after fix round k; the review writes its resume marker from them and must not infer either. Pass `BASE` — the `Base commit:` in the slice's latest `## Slice SLICE-XXX - In Progress` entry (never a snapshot, on any iteration); the slice is uncommitted during review, so the reviewer diffs the working tree against it — and **SDD_ROOT**, which that diff leaves out. On a re-review whose fix round has both snapshots (4c, *The snapshots*), also pass `SNAPSHOT` and `FIXED` — that round's *before fix* and *after fix* SHAs — and `PREVIOUS REVIEW`, the review document of iteration N − 1 that the fix answered: the body then checks that review's findings and what the fix changed, runs only the tests that change can affect, and runs the whole suite and the trace check only when it would pass the slice — the trace check also when the previous review had a Tracing Lens finding; the eval check reads the run of record in full (`bodies/slice-review.md` → Step 4.5). On every other re-review — an iteration with no usable pair, or the first review after an `## Awaiting Slice Resolution` block — pass `PREVIOUS REVIEW` alone, the slice's latest review document after its latest `In Progress` entry: the body reviews in full and numbers its findings on from that review's (`bodies/slice-review.md` → Step 5.6). Pass none of the three on a slice's first review (iteration 0 after its `In Progress` entry). The review document is `SDD/.records/reviews/REVIEW-SLICE-SLICE-XXX-[feature-name]-iter<N>-[YYYY-MM-DD].md` — one per iteration, so a re-review never overwrites the review before it. When the spec's `agent_security:` gate is `true` or `auto`/absent, pass the resolved **CATALOG** path, the resolved gate value (`agent_security: true` or `agent_security: auto`), and the panel review `SDD/.records/reviews/PANEL-SPEC-[feature-name]-[YYYYMMDD].md` so the body's Agentic-Surface Lens can run over the slice's file set and check it against the panel's `AI Agent Security Findings` and `Abuse cases to cover`.

**Tracing (4b).** With `tracing: on` the body's Step 5.8 runs the application's trace run once the slice's tests pass, writes TRACE_TREE, and compares it with the marked nodes on this slice's `Traced nodes:` line and those of the slices before it — never a later slice's. On a re-review with `SNAPSHOT` the lens is deferred while the review has findings, and runs when it would pass the slice or when the previous review had a Tracing Lens finding (`bodies/slice-review.md` → Step 4.5). With `tracing: off` the body records that the lens was skipped.

**Evals (4b).** With `evals: on`, before every 4b review — the first and each re-review — the orchestrator makes the eval run of record at `SCOPE = SLICE-XXX` and the review's `ITER`, appends its `## Eval Run SLICE-XXX iter <N> - …` line, and passes the review the eval run line and EVAL_RESULTS. The run puts every case built so far to the application, so an earlier slice's case that this slice broke fails here. The body's Step 5.9 reads the run and the eval files against the cases on this slice's `Evals:` line and those of the slices before it. With `evals: off` no run is made and the body records that the check was skipped. A run that ends `UNAVAILABLE` twice stops the flow on `## Awaiting Eval Run` before the review starts — the slice's fix-round cap is not touched by it.

Tracing and eval findings are ordinary findings of the slice review, counted in its marker like any other.

### Per-slice 4c — Address per-slice findings
If the review left a HIGH or MEDIUM finding open, spawn an **`agent-engineering:sdd-workhorse`** fix subagent **with the per-spawn model override `opus`** running `bodies/fix-round.md` with `MODE: slice`; it fixes those and leaves the LOW findings listed. The slice goes on to 4c.6 when its latest review has no HIGH and no MEDIUM — the orchestrator reads that from the review marker, never the review: `## Review SLICE-XXX iter <N> - APPROVED | REJECTED (h HIGH, m MEDIUM, l LOW)`, written by the review with all three counts (`N` = the `ITER` in its prompt).

**Cap (REQ-012):** max 2 fix-and-re-review iterations, with a progress-stall check — progress = HIGH strictly decreased, or, when HIGH was already zero, MEDIUM strictly decreased. The cap counts the `## Fix SLICE-XXX iter <k>` lines after the slice's latest `In Progress` entry and, once an `## Awaiting Slice Resolution` block follows that entry, only those after the latest such block; lines above the `In Progress` entry belong to an earlier run of that ID (a replaced plan's slice) and never count.

**A HIGH the whole-suite run raised is set aside by the stall check.** A re-review after a snapshotted fix round runs the whole suite only when it would otherwise pass the slice (`bodies/slice-review.md` → Step 4.5), so a failure there was hidden from earlier reviews and says nothing about the loop's progress. Such a review writes `## Whole Suite SLICE-XXX iter <N> - <w> HIGH raised` directly before its marker, and its HIGH for the stall check is h − w. Only a `Whole Suite` line directly above the marker counts (one elsewhere is left by an unfinished attempt). Its findings are fixed like any other; the cap is unchanged.

**A finding in lines the fix itself wrote is set aside too.** A re-review given the snapshot pair tags each new finding in lines the fix added or changed `[fix-added]`, and writes `## Fix-Added SLICE-XXX iter <N> - <a> HIGH, <b> MEDIUM` above its marker (above the `## Whole Suite` line when there is one; `bodies/slice-review.md` → Step 4.5). For the stall check its HIGH is h − w − a, and its MEDIUM m − b. Only a `Fix-Added` line in that place counts. A review whose open HIGH and MEDIUM are all fix-added counts as progress. **One extra round:** when the review that ends the second round is `REJECTED` and every open HIGH and MEDIUM in it is fix-added (a = h and b = m), run one more iteration — snapshot, fix, snapshot, re-review — instead of halting. At most one per cap: the extra round's own review is never followed by another. If it is `REJECTED`, halt as below, with `(extra round used)` after the round count.

**One iteration k = snapshot → fix → snapshot → 4b re-review.** The fix subagent runs `bodies/fix-round.md` with `MODE: slice` and `MARKER: ## Fix SLICE-XXX iter <k> - Complete`, and receives the review, the active spec, **SPEC_READING**, the IMPLEMENTATION-PLAN path, `BASE`, **SDD_ROOT**, **HOSTILE_INPUT**, **TEST_INTEGRITY**, **FIT**, **STATE_MODEL**, **OPEN_FINDINGS** when there are any, and the two gate lines; it appends the marker to `progress.md` when done. These lines, the snapshot lines, and the review markers are the phase-detection markers for a resumed run.

**The snapshots** tell a re-review what the fix changed, so it need not read the whole slice again. The orchestrator takes each from the repository root with:

```bash
python3 "$SKILL_ROOT/scripts/snapshot.py"
```

It prints the SHA of a commit holding the working tree as it is (untracked files included, git-ignored ones left out) that no ref points to; the index, HEAD, branches, and the stash are untouched, and the fix sees nothing of it. Two per iteration k:

1. **Before fix** — immediately before the fix spawn: append `## Snapshot SLICE-XXX iter <k> - before fix <sha>`.
2. **After fix** — immediately before the re-review of iteration k is spawned (after — evals on — the eval run of record): append `## Snapshot SLICE-XXX iter <k> - after fix <sha>`. Taken this late, it holds exactly the code the reviewer reads, whatever ran after the fix.

The *before fix* snapshot is taken once. When its line is already there after the slice's boundary (its latest `In Progress` entry, or the latest `## Awaiting Slice Resolution` after it), it is not taken again: a fix spawned again after a failure, or continued after a handoff, keeps the snapshot of its first attempt — a new one would hide what the first attempt changed. The *after fix* snapshot is taken again before every attempt at the re-review that starts from the beginning — a resumed session's, the second-model route's retry, its fallback to the Claude route — because a failed attempt may have left a change behind; the latest line is the one passed. Only a continuation after a handoff (`phases/rare/handoff.md`) is given the one its first spawn had. **Before passing the pair, the orchestrator checks that git still has both** (`git cat-file -e <sha>^{commit}` for each). With the *before fix* line there, the re-review is passed both SHAs and the previous review (4b). **An iteration with no *before fix* line is reviewed in full** — the first iteration after an `## Awaiting Slice Resolution` block (the user's own changes were never snapshotted). So is an iteration whose snapshot git cannot find, or could not take — the check above fails, or a snapshot command fails: append `## Snapshot SLICE-XXX iter <k> - unusable (<the error, one line>)` and pass the review neither `SNAPSHOT` nor `FIXED`, only `PREVIOUS REVIEW` (4b); that line is the latest for the iteration, so a resumed session does the same.

**On halt (cap exhausted or progress stall)** the flow stops — building later slices on unresolved findings compounds them. The slice does NOT proceed to 4c.6, and no later slice starts. The orchestrator appends this halt block to `progress.md`, shows it, and stops:

```markdown
## Awaiting Slice Resolution

SLICE-XXX did not pass its review after <k> fix round(s) (<cap reached | no progress>)[ (extra round used)]. Unresolved: <h> HIGH, <m> MEDIUM.
Latest review: <REVIEW-SLICE path>
Resolve the findings (or amend the SPEC), then run `/sdd-flow continue` — the flow re-reviews the slice from a fresh iteration.
```

**On `/sdd-flow continue`** (`phases/rare/resume.md`): a 4b review in full — no snapshots, `PREVIOUS REVIEW` alone — at one past the slice's highest `## Review SLICE-XXX iter <k>` line, with a fresh 2-round cap and a stall check that starts over from that review. Never resume from the halted iteration's review: the code or the spec has changed since.

**Tracing and evals (4c).** The fix subagent is passed the tracing and evals inputs of the review it answers — its TRACE_TREE (none when that review wrote none: a trace run that failed or could not be rendered), its eval run line and EVAL_RESULTS — whose rules the fix body holds (rules 5 and 6). The loop is otherwise unchanged: the 4b re-review closing each round runs the lens again — always when it passes the slice — and is given a fresh eval run of record, so a tracing or eval finding is re-checked after its fix, under this same cap, stall check, and stop.

### Per-slice 4c.6 — Per-slice commit
Reached when the slice's latest `## Review SLICE-XXX iter <N> - ` marker after its latest `In Progress` entry is `APPROVED`. The **orchestrator**, in this order:

1. **Sets the slice's row to `Complete`** in the IMPLEMENTATION-PLAN's `## Slice Progress` table, with `Test result` `passing` and `Notes` the path of the slice's last review — its last edit before the commit, so the commit carries it. No body sets `Complete`, and the next slice's start refuses while another row is `In Progress` or `Acceptance Check Passing`.
2. **Runs the atomic per-slice commit** (commit conventions in `commands/commit.md`) covering: slice code + tests + the IMPLEMENTATION-PLAN (and the slice file) — and, for the first slice after a re-plan, the 4a.0 archive. The slice's review, trace tree, and eval results stay in `SDD/.records/`, uncommitted. Message references `SLICE-XXX` and `SPEC-XXX`; **no co-author attribution**.
3. **Appends `## Slice SLICE-XXX - Committed`** to `progress.md` — one line, the commit's SHA. It is the marker that the slice is finished. A resumed session that finds the slice's latest review `APPROVED` with no `Committed` line re-enters here; both steps are safe to repeat (the row is already `Complete`; with nothing left to commit, no commit is made and the line reads `already committed`).

If `progress.md` exceeds ~500 lines, rotate it now (`phases/rare/rotation.md`).

### PAUSE (after every slice)
The flow always pauses after a slice's commit, so the user can try it. The pause is for trying the slice, not for reading its code — the reviews have done that. It writes no halt block — it needs no answer: a plain `/sdd-flow continue` starts the next slice, found from the `Committed` line. The message holds, in this order:

1. **Try it — run, then show.** Before writing the message, run each step of the slice's `Try it:` line (the spec's `## Delivery Slices`) that a command can do, from the repository root. Show each command as a copyable block, then the last 20 lines it printed and its exit status. Limits:
   - **No real model call and no paid call.** A step marked `(owner runs)`, and any step a person must do (watch a video, log in), is left to the user, shown as its complete command. An unmarked step is run only when the command itself shows it is local and free — it names a stand-in the spec or the README gives for the model or paid service (a flag, an environment variable, a fixture), or it is plainly one that calls nothing outside the machine (a test, a file check, a local build). In doubt — a spec planned before this rule never marks a step — leave it to the user as well.
   - **Output and scratch files under `$TMPDIR`**, in one fresh folder per pause — never in the repository.
   - **Five minutes per command.** One that runs past it is stopped and shown as `stopped after 5 minutes`.
   - **Nothing is fixed here.** A step that fails, or prints something other than what `Try it:` says to expect, opens the message as `Try it did not do what the spec says: <step>`. The slice is already committed; the user decides — a re-plan, or continue.

   Running a command is not reading code: the orchestrator reads only what the command printed.
2. **Brief check.** Read the `## Design Brief Check` section of the slice's last review document — the file, not the subagent's return — and quote it as one line: `Brief check: delivers [outline entry]. Outside the approved footprint: [none | N file(s) — list]`. The review already raised each such file as a finding.
3. **Re-plan.** The `Re-plan:` line of the slice's last review document — read from the file, like the brief check — quoted as it stands. When it says `yes`, add `Say "re-plan" (with what you want changed) to revise the plan; otherwise continue.` When the review has no such line: `The slice review has no Re-plan line, so whether it advises a re-plan is unknown: <path>`. A change to the plan or the spec the user asks for is a re-plan (below).
4. **Evals** (evals gate on only). The latest `## Eval Run SLICE-XXX iter <N> - ` line this slice has after its latest `In Progress` entry, as `Evals: <what follows the dash>`; when that run wrote results, add `Every run's score and output: <its EVAL_RESULTS path>` — the path the orchestrator built; it never opens the file. Information only: the pause accepts nothing (EVALS §9).
5. **Growth.** Run `python3 "$SKILL_ROOT/scripts/growth.py" --base <BASE> --brief <BRIEF>`, `BASE` = the `Base commit:` under `## Feature - Implementing`, and show its three lines as they print: the feature so far against the budget the user approved. The first line ends with tests per source line and with what the counts left out (data files, lines from the plugin's templates). Tests per source line is a warning sign, never a limit — well above 1 often means tests sized to the code's shape rather than its behaviour (TEST_INTEGRITY §1, rules 4–6 and *How many tests*). On exit 3 (no budget in the brief) show `Growth: the brief has no growth budget`. Information only: the pause stops anyway, and the budget is checked for a stop once, before the final commit (4h).
6. **LOW findings** — only when the slice's last review marker has a LOW count above zero: `LOW findings, listed and not fixed: <l> — <that review's path>, under LOW Findings`. The orchestrator builds the line from the marker and the path; it does not open the review.
7. **Worth-building** (the plan's first slice only — the first `## Slice SLICE-XXX - Committed` after the latest `## Planning - Accepted`): `First slice done in [N] review round(s) — /worth-building recheck compares the plan with what this slice actually cost, before the next [M] slice(s) are built.` `N` is the slice's `## Review SLICE-XXX iter <k> - ` lines after its latest `In Progress` entry; `M` the slice-table rows not `Complete`. Omit when no slice remains. A reminder only; the orchestrator never runs the skill.
8. **Next:** the next slice in the queue.

**A re-plan, when the user asks for one** at the pause, in words: append `## Re-plan Requested` with the request verbatim to `progress.md`, then run the re-plan (`phases/rare/replan.md` → Running the re-plan) — the brief is revised, the design gate stops for approval, planning re-runs (3a–3g), and implementation resumes at 4a.0, which clears the replaced plan away.

---

## End-of-feature cycle (runs once after the last slice's 4c.6 lands — its `Committed` line is written and no later row is `Not Started`)

Run 4b–4j of `phases/end-of-feature.md` exactly as written there — the same bodies, inputs, route, eval runs of record, markers, and stops — with these per-slice points:

7. **4b — Code review across the assembled feature** (`## Review FEATURE iter 0 - …`). The one review that reads every slice together; each slice has had its own review, so it looks hardest at what none of them could see.
8. **4c — Address code review findings.**
   - **4e.5 — Final check (always runs).** The security verification over the assembled feature — a later slice's path that an earlier slice's security rule must hold on included — the whole suite, and the last-look test checks; with `tracing: on` the Tracing Lens at `SCOPE = FEATURE`, the one comparison of the whole planned call graph with a single run; with `evals: on` the Eval Check on a run of record of every case of the feature. 4f does not start until it passes.
9. **4f — Implementation completion** (`bodies/implementation-complete.md`).
10. **4h — Commit checkpoint** (stops only for a sign-off or a growth overrun; halt block `## Awaiting Commit Approval`). The scores it shows are those of the final check's last run, not of any slice's. Its brief-check line, and 4j's report, take the per-slice form: collect each slice review's `## Design Brief Check` (`grep -A3 '^## Design Brief Check' SDD/.records/reviews/REVIEW-SLICE-*-[feature-name]-*[0-9].md` — the `[0-9]` leaves out a failed run's `.attempt<N>-void.md` copies) and report how many slices stayed inside the approved footprint, listing the exceptions.
11. **4i — End-of-feature commit.** For a tiered spec, the in-review task mirror runs first (right after 4f, before any 4h stop). Covers: fix code from 4c and from the 4e.5 fixes, completion artifacts from 4f — per-slice code is already committed in each 4c.6; reviews, trace trees, and eval results stay in `SDD/.records/`, uncommitted. Then `## Implementation - Committed`.
12. **4j — Announcement.** Surface any ADRs, append `## Feature - Done`, and perform the feature-completion rotation (`phases/rare/rotation.md`).
