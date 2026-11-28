# Review a Vertical Slice

You are a spawned subagent in an orchestrated /sdd-flow run. Your prompt provides resolved artifact paths and identifiers — use them verbatim. This file is your complete instruction set. Do not spawn subagents or invoke slash commands/skills, even if an Agent/Task tool is available — the flow’s flat-orchestration contract forbids it; all work happens inline in your own context.

You are conducting a per-slice code review for a single `SLICE-XXX` within a feature whose SPEC declares `delivery_mode: per-slice`.

## Active-Slice Resolution Convention (shared with slice-start and the per-slice commit)

Per SPEC MODULE-002 active-slice fallback asymmetry:

1. **Explicit `[SLICE-ID]` argument** — if provided, use it. Validate against `^SLICE-\d{3}[a-z]?$` BEFORE interpolating into any path (REQ-024 / SEC-003 path-traversal prevention).
2. **IMPLEMENTATION-PLAN's `## Slice Progress` row** at `In Progress` — this review covers implemented code, so it expects that row.
3. **Error** — never silently pick. If priority 2 yields multiple candidates, return a failure to the orchestrator listing them. Write no stop note to `SDD/.records/progress.md`.

## Inert-Mode Gate

This review requires `delivery_mode: per-slice`. **Slice commands are inert in whole-feature mode** (per REQ-007 + EDGE-002).

### Step 1: Use the active SPEC and IMPLEMENTATION-PLAN named in your prompt

The active SPEC and the IMPLEMENTATION-PLAN are the paths in your prompt. Do not list `SDD/requirements/` or `SDD/implementation/` to find or choose one — a repository holds several specs as soon as a second feature or tier exists, and only the orchestrator knows which is active.

If either path is missing from your prompt, or the file is missing or unreadable, return a failure to the orchestrator: `Active SPEC or IMPLEMENTATION-PLAN path missing or unreadable: <path or "not given">. Slice review cannot proceed.` Write no review and no stop note.

### Step 2: Read `delivery_mode:` from the SPEC frontmatter

The canonical enum is exactly `{whole-feature, per-slice}` (lowercase, hyphenated). Branch:

- **`per-slice`** → continue with this review's normal behavior.
- **`whole-feature`** → emit the REQ-007 verbatim inert message and exit cleanly with NO partial state writes:

  ```
  This review requires `delivery_mode: per-slice` in the spec frontmatter. Current spec uses `delivery_mode: <value>`. Use whole-feature implementation mode instead, or set `delivery_mode: per-slice` in your spec and re-run the planning phase.
  ```

- **Field missing, or any other value** → fail per REQ-001 validation: `Invalid delivery_mode value '<value>' in <spec-path>. Allowed values: whole-feature, per-slice. Edit the spec frontmatter and re-run the planning phase.`

## Slice-ID Validation (REQ-024 / SEC-003)

Slice-ID arguments MUST be validated against the regex `^SLICE-\d{3}[a-z]?$` BEFORE being interpolated into any read or write path. On regex mismatch, refuse with the REQ-007 message-discipline shape: `Invalid SLICE-ID argument '<arg>'. SLICE-ID must match the pattern SLICE-### (three digits, optionally one lowercase letter).`

> **Canonical regex source (resolves L-4):** see `bodies/slice-start.md` § "Slice-ID Validation" — that section is the canonical home for this regex. Any future change (e.g., 4-digit slice IDs) MUST be coordinated across `bodies/slice-start.md`, `bodies/slice-review.md`, `phases/protocols.md`, `phases/implementation-per-slice.md`, and `SCOPE_RE` in `scripts/site-diff.py` in a single commit.

## `## Slice Progress` Table — Binding Schema (REQ-022, reference)

- **Columns:** `SLICE-ID | Name | Status | Acceptance check | Test result | Notes`.
- **Status enum:** `Not Started`, `In Progress`, `Complete`.
- This review does NOT modify the table; the orchestrator sets `Complete`, `Test result`, and `Notes` at the per-slice commit (4c.6).

## Step 3: Resolve the active SLICE-XXX

Apply the **Active-Slice Resolution Convention** above. Expected status for this review: `In Progress`.

- **`[SLICE-ID]` provided:** verify the row exists in `## Slice Progress` and is at `In Progress`. If at `Not Started`, fail per EDGE-003: `No implementation found for SLICE-XXX. Run slice-start SLICE-XXX and implement the slice before review.`
- **No argument, single matching row:** use it.
- **No argument, multiple matching rows:** return a failure to the orchestrator listing the candidate rows; write no review and no stop note.
- **No argument, zero matching rows:** fail with: `No slice currently In Progress in <IMPLEMENTATION-PLAN-XXX-...md>. Run slice-start <SLICE-XXX> first.`

## Step 4: The slice's file set

The slice's file set is **the files actually modified for this slice** (the git list). **The slice is uncommitted while you review it** (the per-slice commit lands only after review and fixes), so compare the working tree against the slice's base commit `BASE` — never `BASE..HEAD`, which compares two identical commits and is always empty. SDD artifacts are excluded; they are not slice code. `SDD_ROOT` is the records folder your prompt names (`SDD` when it names none) — in each command write the value of SDD_ROOT in its place, inside the same quotes; a pathspec left reading `SDD_ROOT` excludes nothing:

```bash
git diff --name-only --no-renames BASE -- . ':(exclude,literal)SDD_ROOT'           # tracked files modified, deleted, or renamed (old and new path)
git ls-files --others --exclude-standard -- . ':(exclude,literal)SDD_ROOT'         # new, untracked files (git diff never lists these)
```

`BASE` comes from your prompt. **Never guess it from HEAD** — after a resume or a re-run HEAD may already include the slice, and the diff would silently come back empty. If your prompt has no `BASE`, take it from the `Base commit:` line of the slice's latest `## Slice <SLICE-XXX> - In Progress` entry in `progress.md`. If neither exists, stop and return "BASE missing for SLICE-XXX" without writing a review. If `BASE` is `none` (the repo had no commits), use the empty tree from `git hash-object -t tree /dev/null` (computed, not hard-coded, so SHA-256 repositories work).

Untracked files have no diff: review them **in full**.

The spec's `Modules touched` is not compared with this list: a file outside what the design brief approved is a Fit Lens finding (FIT §2), and a test, a fixture, or a document a slice needs is not a divergence. `Modules touched` still decides which requirements Specification Alignment checks and the depth of Risk-Tiered Review.

**Slice-scoped review caveat — shared/foundation files:** if the slice's file set includes a file that was also modified by an EARLIER slice (foundation file shared across slices), the review focuses on THIS slice's diff only — use `git diff BASE -- <path>` (working tree against the slice's base) to scope the diff. An untracked file has no diff — review it in full. The earlier slice's review owns the earlier slice's diff; this slice owns its own.

## Step 4.5: A re-review after a fix round (only when your prompt gives `SNAPSHOT`)

On a re-review whose fix round the orchestrator snapshotted, your prompt gives three more inputs: `SNAPSHOT`, a commit holding the working tree as it was before the fix; `FIXED`, one holding it as the fix left it; and `PREVIOUS REVIEW`, the review document the fix answered. The slice's first review read the whole slice and ran the whole suite; an earlier re-review may have run only some tests. This one checks that its findings are fixed, reads what the fix changed, and runs the tests that change can affect — no more, until it finds nothing. If your prompt gives only some of the three, or git cannot diff the two commits, review the slice in full, as the steps below say, and write why on the `Re-review:` line; never take a snapshot yourself or guess one. A review in full that is given `PREVIOUS REVIEW` (the orchestrator passes it alone after a stop, or with an unusable snapshot) still writes `## Earlier Findings` from it and numbers on from it (Step 5.6).

- **The change** is `git diff --name-only --no-renames SNAPSHOT FIXED -- . ':(exclude,literal)SDD_ROOT'`, and `git diff SNAPSHOT FIXED -- <file>` for what changed in a file. Both are commits, so a file the slice created and has not committed shows only what the fix did to it. Step 4 still runs as written: the file set is what Step 5.7 refers to.
- **Every finding of PREVIOUS REVIEW** is listed in `## Earlier Findings` as Step 5.6 says — evidence of `fixed` being the change that fixed it and the test that now fails without it — whether or not the code it is about changed.
- **Step 5 reads the change only.** Specification alignment for the requirements the changed code serves; test alignment and the Test Integrity Lens over the tests the fix added or changed, with `SNAPSHOT` in place of `BASE` for what changed; the Agentic-Surface Lens and the Fit Lens over the changed files; risk-tiered depth for the modules the change touches; the tier rules over what the fix added. Code the fix did not change was read by the previous review and is not read again: raise nothing there, except a HIGH you see without looking for it.
- **Fix-added findings.** A new finding — not in PREVIOUS REVIEW, and not raised by the whole-suite run below — whose location is a line the fix added or changed (a `+` line of `git diff SNAPSHOT FIXED -- <file>`) carries `[fix-added]` after its title. When you write your marker, append `## Fix-Added <SLICE-XXX> iter <N> - <a> HIGH, <b> MEDIUM` (zeros included) in the same append, directly above the marker — above the `## Whole Suite` line when you write one. A review in full writes no such line: it has no fix to measure against.
- **Step 5.5** walks the checklist items the change touches; mark each other one `N/A — unchanged since PREVIOUS REVIEW`.
- **Step 5.7** compares the change, not the whole git list, with the brief.
- **The tests you run are the ones the change can affect, not the whole suite.** The scoped set is:
  1. every test file the change adds or modifies;
  2. every test file that reaches a module the change modifies — directly, or through other application modules: search for the importers of each changed module, then for their importers, until you reach test files or find nothing new; a fixture or `conftest.py` that reaches it brings in every test file that uses it — and every test file that names a non-code file the change modifies (a prompts file, a config file, a data file);
  3. the slice's acceptance check, and the tests named in the evidence of each finding of PREVIOUS REVIEW.

  Run them with the project's own test command, narrowed to those files. **The scoped set is the whole suite** when the change touches what decides how tests are collected or run (`conftest.py`, `pytest.ini`, the test section of `pyproject.toml`, `jest.config.*`, `package.json` scripts, a CI workflow, a `Makefile` target), or when you cannot tell which tests reach a changed module or read a changed non-code file — a module loaded by name at run time, a plugin registry, a resource found by a pattern. Name the test files you ran, and the pass count, on the `Re-review:` line.
- **The whole suite at the end, when this review would pass the slice.** When every step is done and your findings are zero HIGH and zero MEDIUM, run the whole suite and then Step 5.8 in full, before you write the marker — when OBS_RECORD's trace run is the whole suite, that one run serves both, and when the scoped set was already the whole suite, that run counts and is not repeated. A test that fails there is a finding of this review: HIGH, `[needs-code-or-test]`, naming the test and the changed code it reaches; a Tracing Lens finding is counted as Step 5.8 says. Whenever you made this run, append `## Whole Suite <SLICE-XXX> iter <N> - <w> HIGH raised` to `progress.md` as the line directly before your marker, in the same append — `w` being the HIGH findings this run raised, zero included. The stall check sets them aside, and reads the line only when it sits directly above the marker it belongs to, so a line left by an earlier attempt at the same review never counts (`phases/implementation-per-slice.md` → 4c). With any finding before that point, make no whole-suite run beyond the two this step requires (a scoped set that is the whole suite; the trace run below): the next re-review reads the code that will be committed, and a slice leaves the loop only through a review that ran the whole suite on it.
- **Step 5.8 is deferred while findings remain.** This rule takes precedence over Step 5.8's own text and LENS's step 1 on a re-review. Run it in full, as on a first review, when this review would pass the slice (above), or when PREVIOUS REVIEW had a Tracing Lens finding — then its trace run checks that finding, and, when it is the whole suite, it is also the run the bullet above asks for. Otherwise write the body of `## Tracing Lens` as the one line `Deferred — this re-review found <n> finding(s) before it; the trace run is made by the re-review that finds none`.
- **Step 5.10 runs in full**, as on a first review: a fix anywhere can open a path to a forbidden move, so the as-built model is drawn again from every write to the state.
- **Step 5.9 runs in full**, as on a first review: it reads the eval run of record the orchestrator made after the fix, so every case in scope is checked again.
- The marker, the iteration cap, and the stall check are unchanged.

## Step 5: Apply the code review process, scoped to the slice's files

Apply the following review process to the computed slice file set. The full review priority order applies:

1. **Specification Alignment (70%)** — verify the slice's REQ/EDGE/FAIL coverage from the SPEC. Restrict to REQ-XXX/EDGE-XXX/FAIL-XXX entries the slice's `Acceptance check` and `Modules touched` cite (a slice need not cover ALL of the feature's REQs — only its own).
2. **Context Engineering (20%)** — verify the slice's section in the IMPLEMENTATION-PLAN's `## Slice Progress` table reflects the work done.
3. **Test Specification Alignment (10%)** — verify tests exist and pass for the slice's contribution; verify test type coverage (unit / integration / E2E) is appropriate for the slice's surface.

**Carried spec findings.** When your prompt gives `OPEN_FINDINGS`, read its last `### Carried to implementation`. Each item not marked `settled at 3g` whose ids this slice covers must be settled in the code as the item says, with its line under `### Carried Spec Findings` in the IMPLEMENTATION-PLAN; one that is not is a finding, rated by SEVERITY. A settled item is not a departure from the SPEC, and the SPEC's own wording there is not a finding.

**Test Integrity Lens (mandatory, every slice).** Item 3 asks whether the slice's tests exist and pass; this lens asks whether they are real — and whether the tests or the code were bent to get the green run. Read the standard at the `TEST_INTEGRITY` path in your prompt and run it **as written**, on this slice's requirements and the test files in this slice's changes: checks T1–T8 (§3), at the depth §4 gives for each module's `Risk:` tier, with `BASE` from your prompt and `### Test Changes` from the IMPLEMENTATION-PLAN. It is an overlay on the 70/20/10 split, and it runs after the slice's tests have passed. Make every mutation and probe in a scratch copy of the working tree (TEST_INTEGRITY §8), never in the working tree. Write the `## Test Integrity` section in the shape §6 gives; its findings are ordinary findings of this review, counted in the marker, each tagged `[needs-code-or-test]`. **A HIGH lens finding rejects the slice.** If your prompt has no `TEST_INTEGRITY` path, return a failure to the orchestrator naming it.

**Fit Lens (mandatory, every slice).** Read the standard at the `FIT` path in your prompt and run it **as written** over this slice's changes: its four questions (§1), reading the code around each changed area and not just the diff, and its grading (§3); Step 5.7 applies its footprint rule (§2). Write the `## Fit and Size` section; its findings are ordinary findings of this review, counted in the marker, and a MEDIUM rejects the slice. If your prompt has no `FIT` path, return a failure to the orchestrator naming it.

**Apply Risk-Tiered Review Depth** per the slice's `Modules touched` field. For each MODULE-XXX in the slice's `Modules touched`, read the `Risk:` field from the SPEC's `## Modules` section and apply the matching depth:

- **`high` risk** — full internals review: examine every function, branch, and data mutation in the module's files; flag any missing error paths, unvalidated inputs, or state-consistency gaps.
- **`medium` risk** — default review: examine public interfaces, key internal logic paths, and error handling; spot-check internals where the acceptance criteria indicate risk.
- **`low` risk** — tested-boundary review: verify the public contract and acceptance-check tests; skip deep internals unless a surface signal (irreversible action, security-sensitive path, financial data) warrants escalation.

**Implausible-tier override:** if a module is marked `low` but you observe it touches state that is irreversible, security-sensitive, or financial, escalate to `medium` or `high` and note the override in the Module Review Log.

**Agentic-Surface Lens (conditional).** Your prompt carries the resolved gate value. `agent_security: true` → run the lens over this slice's file set. `agent_security: auto` → run it only if this slice's files contain an agentic surface (model call, tool/MCP definition, agent memory or retrieval store, inter-agent messaging, or a model output driving an external action). **No catalog path in your prompt** → the gate is closed for this run (the spec says `false`): skip the lens. (A catalog path with no gate value: read `agent_security:` from the SPEC's frontmatter; absent means `auto`.) When it runs, read the control catalog at the path your prompt provides (`skills/ai-agent-security-review/references/owasp-ai-agent-controls.md`) and apply **Section 4 (Code-Level Checks)** only — Section 3 is spec-level and was covered at Step 3c. Also read the panel review named in your prompt (`SDD/.records/reviews/PANEL-SPEC-*`): its `#### AI Agent Security Findings` block and that block's **Abuse cases to cover**. Code in this slice that contradicts a finding the spec panel resolved is a spec-to-code regression — raise it, at least MEDIUM. Report findings under a `## AI Agent Security` heading in the slice review document, with `file:line` evidence and concrete code resolutions; a HIGH finding rejects the slice. When the lens is skipped, record the one-line reason instead. Close the lens with the catalog Section 5 abuse cases this slice's files make relevant — starting from the panel review's **Abuse cases to cover** rows that this slice's files reach — each with its expected denial and the test that covers it. A test covers a case only if it performs the attack and asserts the expected denial. Raise every uncovered case as a HIGH finding (Resolution: the test to add) — it rejects the slice like any other HIGH.

**Respect the tier (tiered specs only).** When the SPEC's frontmatter carries `tier:` (the delivery tier — not a module's `Risk:` tier), read the tier standard at the **TIERS** path in your prompt and the SPEC's `## Deferred to Later Tiers` before raising findings. Do not raise a finding for behaviour that section lists as deferred — it was left out on purpose. Do raise one, at HIGH and titled `Unsafe to defer`, when the code breaches the standard's floor for a deferred item: most often a deferred case the code can reach that fails quietly instead of visibly. And raise one for anything **built ahead** — an abstraction, parameter, option, hook, flag, or dependency that no requirement of this tier uses: MEDIUM by default, HIGH when it adds a moving part (a dependency, stored state, a background process). The resolution is removal; "a later tier will need it" is not a justification. Everything this tier does build is reviewed in full.

## Step 5.5: Project Review Checklist Walk (conditional)

Projects often carry their own review checklist — a `CLAUDE.md`/`AGENTS.md` section listing pre-merge checks, a conventions doc, a PR template. **A checklist only fires if the reviewer is told to walk it**, so walking it is a required step here, not a nicety: the review process in Step 5 covers SPEC alignment, tests, and fit, and knows nothing about project-local obligations (register the feature in an index, update a status table, bump a compatibility matrix).

**Discovery (bounded — do not scan the whole repo).** In priority order, take the FIRST that exists:

1. An explicit checklist path passed in your spawn prompt.
2. A section in the repo-root `CLAUDE.md` or `AGENTS.md` whose heading names a review checklist, pre-merge checks, definition of done, or equivalent.
3. The same in a `CLAUDE.md`/`AGENTS.md` inside a directory the slice's file set touches (nearest-ancestor wins).
4. A repo-root `CODING_STANDARDS.md` — a standards file read at review time only (the `retro` skill proposes one for judgement-call rules).
5. `.github/PULL_REQUEST_TEMPLATE.md`, or a `docs/`-level review checklist the root doc points to by name.

If none exists, record one line in the review document — "No project review checklist found — searched: <the locations you checked>" — and move on. Absence is a normal outcome, not a finding.

**The walk.** When a checklist is found, walk **every** item explicitly, in order, and record a verdict per item. Never infer a blanket pass, never silently skip an item, and never summarize the checklist as "followed":

- **PASS** — verified, with the evidence (`file:line`, command output, or artifact path) that establishes it.
- **FAIL** — the item is not satisfied. Raise it as a normal review finding at the severity its content warrants, in the slice's findings section, and name the checklist item.
- **N/A** — genuinely out of scope for this slice's file set, with the one-line reason. "The slice didn't touch it" is only N/A when the item is scoped to code; a project-registry or status-table item usually applies to EVERY slice that adds a feature.

Items outside the slice's file set still apply when the checklist item is about project-level bookkeeping rather than code. Scope the walk to the slice's contribution, not to the slice's diff.

## Step 5.6: Severities and the marker

Every finding of this review is raised once, at its severity, in `## Slice-Specific Findings` or in the section of the lens that raised it. Rate every finding you judge by **SEVERITY** (at the path in your prompt): its impact and who can make it happen, with a `Trigger:` and an `Impact:` line under the title of every HIGH and MEDIUM. A finding whose severity a reference or a rule of this body fixes keeps that severity.

**The finding line.** Every finding — any severity, in any section, the sections a reference gives the shape of included — opens with exactly one line:

```
FINDING F<n> | <HIGH|MEDIUM|LOW> | <file:line, or file, or -> | <open|fixed>
```

For example `FINDING F3 | MEDIUM | src/cart.py:42 | open`; the title and the rest of the finding follow on the next lines. A finding of this review is `open`. Numbers run through the slice's reviews: with no `PREVIOUS REVIEW`, start at `F1`; with one, a new finding takes the next number after the highest `F<n>` anywhere in `PREVIOUS REVIEW`, and an earlier finding still open keeps its own. A number is never reused. A finding a second section repeats (a FAIL checklist row, `## LOW Findings`, the Design Brief Check) is named there by its `F<n>`, with no second line. Where a reference's shape writes `<#>` or "numbered with the review's others", that is the `F<n>`.

**Earlier findings.** When your prompt gives `PREVIOUS REVIEW`, every ID in it — each of its `FINDING` lines, and each line of its own `## Earlier Findings` — is listed in `## Earlier Findings` by its ID and new state, on a line of its own — `F3 | fixed` or `F3 | open` — and then its evidence, so every ID of the chain stays in each review and none is reused: for an ID already `fixed` there, `already fixed — <PREVIOUS REVIEW's file name>`; for `fixed`, the change or the code that fixed it and the test that now fails without the fix; for `open`, what still fails. A finding still `open` is a finding of this review again, under its own number and at its severity, with its `FINDING` line.

**A review with no finding** — no `FINDING` line anywhere in the document — writes the whole line `No findings.` in it, on a line of its own and outside any fenced block, under `## Slice-Specific Findings`: that line is how the defect ledger (`scripts/ledger.py`) knows a clean review from a malformed one, and refuses a review that has neither.

**A review with no open HIGH and no open MEDIUM passes the slice.** A LOW finding is listed, not fixed: write each one under `## LOW Findings (listed, not fixed)` in the template below — the owner sees the list at the slice pause and in the end report — and nothing sends it to a fix round.

When the review document is written, append to `SDD/.records/progress.md` exactly `## Review <SLICE-XXX> iter <N> - APPROVED | REJECTED (<h> HIGH, <m> MEDIUM, <l> LOW)` (`N` = the `ITER` in your prompt — if your prompt gives no `ITER`, return a failure to the orchestrator rather than guess one). `APPROVED` when `h` and `m` are both zero, `REJECTED` otherwise. Always write all three counts, zeros included — the orchestrator reads them from this line. It is a phase-detection marker; do not paraphrase it.

## Step 5.7: Design Brief Check

Read the design brief at the path in your prompt (`SDD/requirements/DESIGN-[###]-[feature-name].md`; your prompt states its approved revision and tier). The user approved it before the spec was written; this step tells them whether the slice stayed inside it. Compare the git list from Step 4 against the brief's "What changes where" table as FIT §2 says — a file that existed at `BASE` against its areas, a file the slice adds (the untracked list from Step 4, and `git diff --name-only --no-renames --diff-filter=A BASE -- . ':(exclude,literal)SDD_ROOT'`) against the paths it names — and against its delivery outline, and write the `## Design Brief Check` section of the review document (template below).

**A changed file outside the footprint is a fit finding** (FIT §2): raise one per such file, graded by FIT §3, unless the SPEC's `## Deviations from Design Brief` records it. If your prompt names no design brief, write `No design brief — check skipped.` as the section's body.

## Step 5.8: Tracing Lens (conditional)

Your prompt carries the line `tracing: on` or `tracing: off` — the decision the orchestrator recorded when the spec was planned. Do not read the spec's `tracing:` field to decide for yourself.

- **`tracing: off`, or no such line** → skip this step and write the one line `Tracing lens skipped — tracing: off` as the body of the review document's `## Tracing Lens` section.
- **`tracing: on`** → your prompt also gives **LENS** (`references/tracing-lens.md` of this skill), **TRACING**, **OBS_RECORD**, **TRACE_TREE_SCRIPT**, and **TRACE_TREE**. Read LENS and run it as written, at `SCOPE = SLICE-XXX`: once the slice's tests pass, run the application's trace run, render the span file to TRACE_TREE with the script, and compare the tree with the marked nodes on this slice's `Traced nodes:` line and those of every slice before it. A later slice's nodes are never held against this one.

The spec planned which entry points, model calls, and external calls each slice brings into existence; this step checks that plan against what a real run recorded. Its findings come only from the fixed table in LENS, at the severities given there. They are ordinary findings of this review: number them with the others, count them in the progress marker, and let a HIGH reject the slice.

## Step 5.9: Eval Check (conditional)

Your prompt carries the line `evals: on` or `evals: off` — the decision the orchestrator recorded when the spec was planned. Do not read the spec's `evals:` field to decide for yourself.

- **`evals: off`, or no such line** → skip this step and write the one line `Eval check skipped — evals: off` as the body of the review document's `## Eval Check` section.
- **`evals: on`** → your prompt also gives **EVALS** (`references/evals.md` of this skill), **EVAL_TEMPLATES**, **OBS_RECORD**, the eval run line (`Eval run: …`), and — when the run wrote results — **EVAL_RESULTS**. Read EVALS and run its §7 as written, at `SCOPE = SLICE-XXX`: the cases on this slice's `Evals:` line and on those of every slice before it are in scope. A later slice's cases are never held against this one.

The spec states cases — written examples, and what must be true of what the model answers to them — and assigns each to a slice. Before this review the flow's main session put the cases built so far to the running application, and that run's last line and results are in your prompt. This step reads the run and the eval files against the spec. **You do not make an eval run yourself;** the one command of it you may run is `--self-test`, which calls no model (EVALS §4). Its findings come only from the fixed table in EVALS §7, at the severities given there. They are ordinary findings of this review: number them with the others, count them in the progress marker, and let a HIGH reject the slice. **A sign-off requirement** — one the spec lists under `### Manual Verification` with a line starting `- [ ] **Sign-off: ` — counts as met in every part of this review when it is implemented and its judged eval has its scores in the run of record (EVALS §9); that the user has not accepted it yet is not a finding.

## Step 5.10: State Check (only when the SPEC has `### State model`)

No gate line: the SPEC decides. When it has no `### State model`, skip this step and write no `## State Check` section. When it has one, read **STATE_MODEL** at the path in your prompt and run its §5 as written, at `SCOPE = SLICE-XXX`: the moves on this slice's `State moves:` line and on those of every slice before it. Draw the as-built model from every write to the state in the repository, not only the slice's files. Its findings come only from STATE_MODEL §6, at its severities; number them with the others and count them in the progress marker. If the SPEC has one and your prompt has no `STATE_MODEL` path, return a failure to the orchestrator naming it.

## Step 5.11: Re-plan

Answer one question about the plan, not the code: **should the rest of the plan change before the next slice is built?** `yes` when what this slice showed means a later slice, the slice order, or the spec is wrong as written — a later slice rests on an assumption this slice disproved, a module will not fit where the spec puts it, a requirement cannot hold as stated, or the slice cost far more than the plan expects of the slices left. `no` otherwise — a finding the fix round can close is never a reason. The orchestrator shows the line at the slice pause and does nothing else with it; the owner decides.

## Step 6: Write the per-slice review document

Write the review output to:

```
SDD/.records/reviews/REVIEW-SLICE-<SLICE-XXX>-<feature-name>-iter<N>-<YYYY-MM-DD>.md
```

`N` is the `ITER` in your prompt: one document per iteration, so a re-review never overwrites the review its fix answered.

Note the **hyphenated date format** `[YYYY-MM-DD]` (uniform across the slice artifact families — REVIEW-SLICE; resolves panel deferred LOW-13).

The review document follows the standard review template (`SDD/.records/reviews/REVIEW-XXX-...md` shape) with these slice-specific additions:

```markdown
# Slice Review: SLICE-<XXX> — [slice name]

## Scope

**Slice:** SLICE-XXX
**Feature:** [feature-name]
**SPEC:** SDD/requirements/SPEC-XXX-[feature-name].md
**IMPLEMENTATION-PLAN:** SDD/implementation/IMPLEMENTATION-PLAN-XXX-[feature-name]-[date].md
**Slice file set (the git list against BASE):**
- <file 1>
- <file 2>
- ...
**Slice changes:** tracked changes in the working tree vs `BASE` = `<commit>`; untracked files reviewed in full: <list or "none">
**Re-review:** <"no — reviewed in full" (with PREVIOUS REVIEW: "no — reviewed in full; PREVIOUS REVIEW <path>") | "after fix round <N>: SNAPSHOT `<sha>` → FIXED `<sha>`; PREVIOUS REVIEW <path>; the change: <files>; tests run: <"whole suite" | the test files>, <passed>/<collected>; whole suite at the end: <"yes, <passed>/<collected>" | "no — <n> finding(s) before it">">

## Earlier Findings

[Whenever your prompt gives PREVIOUS REVIEW, with or without snapshots (Step 5.6): every ID in it — `F<n> | fixed` or `F<n> | open` on a line of its own, then its evidence (Step 5.6). With no PREVIOUS REVIEW: `None — no earlier review.`]

## Slice-Specific Findings

[All standard review sections apply, scoped to the slice's REQ/EDGE/FAIL entries. Each finding opens with its `FINDING` line (Step 5.6).]

## Test Integrity

[The table, the mutation list, and the probe list, in the shape TEST_INTEGRITY §6 gives.]

## Fit and Size

[One line per fit finding (FIT §3) — its `FINDING` line, then `<question or footprint>: <what to remove or merge>` — or `None.`]

## Project Review Checklist Walk

**Checklist source:** <path + section heading, or "none found — searched: ...">

| # | Checklist item | Verdict | Evidence / reason |
|---|----------------|---------|-------------------|
| 1 | <item verbatim> | PASS \| FAIL \| N/A | <`file:line`, command output, artifact path, or N/A reason> |

[FAIL rows are also raised as findings above, at their warranted severity.]

## Tracing Lens

[When the lens ran: the section in the shape LENS §7 gives — trace-tree path with its `Result:` line, the table of marked nodes compared, recorded deviations, spans in no request, and the findings. When it was skipped, the one line: "Tracing lens skipped — tracing: off".]

## Eval Check

[When the check ran: the section in the shape EVALS §7 gives — the eval run line, the results path, the table of cases in scope, the judge, and the findings. When it was skipped, the one line: "Eval check skipped — evals: off".]

## State Check

[Only when the SPEC has `### State model`: the section in the shape STATE_MODEL §7 gives. Otherwise omit it.]

## Module Review Log (Risk-Tiered Depth Applied)

| Module | Declared Risk | Depth Applied | Notes |
|--------|---------------|---------------|-------|
| MODULE-XXX | high \| medium \| low | full \| default \| boundary | [escalations, deviations, justifications] |

## LOW Findings (listed, not fixed)

[One line per LOW finding — `F<n> <title> — <file:line>` — or `None.` Not fixed by this cycle; the owner sees the list.]

## Design Brief Check

- **Delivers:** [the brief's delivery-outline entry or entries this slice corresponds to, quoted — or "no matching outline entry", with what it is instead]
- **Outside the approved footprint:** [`None.` — or one line per changed file outside the footprint by FIT §2 (an existing file under no area, or a new file no row names) and no recorded deviation: the file, `new` or `changed`, why it was touched, and the `F<n>` of its fit finding]

[`No design brief — check skipped.` when the feature has none.]

## Re-plan

Re-plan: [yes | no] — [why, one sentence]

## Decision: [APPROVED / REJECTED]

[Standard review decision rationale. Any open HIGH or MEDIUM — the Test Integrity Lens, the Fit Lens, the Tracing Lens, and the Eval Check included — rejects the slice. LOW findings reject nothing.]
```

## Per-Slice Review Iteration Cap (REQ-013, reference — enforced elsewhere)

This review itself can be re-run any number of times. The **iteration cap of 2 with progress-stall check** (HIGH must strictly decrease across iterations; or MEDIUM when HIGH is zero) is enforced by the orchestrator's per-slice 4b/4c loop, NOT by this review. The fix step runs on HIGH and MEDIUM findings only. On cap or stall the flow stops on `## Awaiting Slice Resolution`, naming this review. The loop is defined in `phases/implementation-per-slice.md` → 4c.

## Flag Inventory (REQ-025 — applies to slice review)

This review introduces NO flags of its own (per SPEC MODULE-002 + REQ-025: `slice-review [SLICE-ID]` — no flags introduced by this feature). The slice-start flag does NOT apply here.

For reference, the slice-command flag inventory across the slice bodies (REQ-025):

| Flag | Command | Default | Notes |
|------|---------|---------|-------|
| `--resume SLICE-XXX` | `slice-start` | Off | Re-attach to In Progress slice. |

## Path Conventions (REQ-016)

This review emits paths under the SDD 2.0.0 layout:

- `SDD/requirements/SPEC-XXX-[feature-name].md`
- `SDD/implementation/IMPLEMENTATION-PLAN-XXX-[feature-name]-[date].md`
- `SDD/.records/reviews/REVIEW-SLICE-XXX-[feature-name]-iter<N>-[YYYY-MM-DD].md`

## Refusal-Message Discipline (REQ-007 / UX-001)

Every refusal path follows the REQ-007 message-discipline standard: name the detected condition, name the resolution path, exit cleanly without partial state writes.
