# CLAUDE.md

Guidance for Claude Code when working in this repository.

## Project Overview

A Claude Code Plugin Marketplace. Three plugins ship from this repo:

- **sdd** — Specification-Driven Development methodology (Research → Planning → Implementation).
- **pace** — Personal Agent Context Engineering for non-coding work (compact → clear session → continue).
- **agent-engineering** — Cross-cutting skills for disciplined AI-assisted development (ADR capture, agent-prompt diagnosis, AI-agent security review) plus `sdd-flow`, a **self-contained** SDD lifecycle orchestrator. As of 1.0.0, `sdd-flow` is a permanent fork of the SDD plugin's content — it ships its own agents, hooks, and phase bodies and does NOT depend on the `sdd` plugin at runtime. The `sdd` plugin remains a standalone, human-driven methodology for external users (frozen at 2.2.0; do not modify it to serve agent-engineering).

`.claude-plugin/marketplace.json` is the source of truth for what the marketplace exposes; each plugin's own `plugin.json` is the source of truth for its version and hooks.

## Plugin Structures

Two patterns in this repo — don't assume one applies to the other.

### Command plugins (`sdd`, `pace`)
```
plugin/
├── .claude-plugin/plugin.json     # metadata + SubagentStop hook
├── commands/                       # phase + utility commands
├── hooks/log_subagent_call.py      # logs subagent transcripts
└── README.md
```
- **sdd commands** include the phase trio (`research|planning|implementation`-`{start,compact,complete}`), plus `research-clarify`, `implementation-test`, `critical-review`, `spec-review-panel`, `adhoc-compact`, `code-review`, `commit`, `context-check`, `continue`. No `monitor` command.
- **pace commands** are only `compact`, `continue`, `commit` — no phase commands (removed in 3.0.0). One generic `compact.md`.

### Skill + self-contained-orchestrator plugin (`agent-engineering`)
```
agent-engineering/
├── .claude-plugin/plugin.json      # metadata + SubagentStop hook (as of 1.0.0) + PreToolUse hook (5.18.0)
├── agents/                         # 10 forked subagent types sdd-flow spawns:
│                                   #   sdd-workhorse (sonnet), sdd-critical-reviewer (opus),
│                                   #   8× sdd-spec-*-specialist (sonnet)
├── hooks/log_subagent_call.py      # logs subagent transcripts
├── hooks/context_guard.py          # sdd-flow's Safety-Net: measures a spawn's context from its transcript, writes its counter file,
│                                   #   refuses all but the handoff's calls past the limit (tests: sdd-flow/scripts/tests/test_context_guard.py)
├── docs/sdd-flow-diagram.md        # human-facing picture of the sdd-flow cycle — update it when a step or a stop changes
├── docs/sdd-lite-diagram.md        # human-facing picture of sdd-lite (which path, the run, what it keeps) — update it when a step or a stop changes
├── docs/sdd-core-diagram.md        # human-facing picture of sdd-core (which path, the run, one slice, the stops, resuming, what it keeps) — update it when a step or a stop changes
├── docs/observability-diagram.md    # picture of the tracing-and-evals proposal (proposals/observability-and-evals-2026-10-04.md) — all four build steps exist: 1 (observability-init), 2 (tracing in sdd-flow), 3 (evals in sdd-flow), 4 (the trace lookup and eval-harvest, 3.13.0); update it when one of them changes
├── docs/loop-engineering.md        # where the plugin stands on the four feedback loops (local, CI, integration, production) and what is missing — update it when a piece it lists ships (BB task CLAUDEPLUG-18)
├── commands/                       # interactive (depth-0) commands the user runs:
│                                   #   adr-capture, prompt-doctor, research-clarify,
│                                   #   critical-review, continue, commit, and four compact commands
│                                   #   (adhoc-compact + research/planning/implementation-compact) that
│                                   #   share ONE contract with continue: file under SDD/.records/compacted/,
│                                   #   its path recorded in progress.md (adhoc Skip: handed to the user instead),
│                                   #   a `## Continuation Priorities` section,
│                                   #   a pending `## Awaiting` block kept latest — change one, check all five
├── skills/
│   ├── sdd-flow/                   # SLIM SKILL.md orchestrator core +
│   │   ├── phases/                 #   one chapter per step, read with SKILL.md (the ~6k-token core every step reads):
│   │   │                           #   setup, research, design-gate, planning (+ planning-inputs.md), implementation-whole-feature
│   │   │                           #   (4a), implementation-per-slice, end-of-feature (4b–4j) (+ implementation-inputs.md for all
│   │   │                           #   three), early-trial (before 4a, when the brief names a trial), protocols (errors); read only when needed: artifact-paths, model-routing, tier-mirror,
│   │   │                           #   and rare/ (resume, handoff, rotation, replan, next-tier, decomposition). A step reads SKILL.md +
│   │   │                           #   its chapter (+ inputs file) — by section, from the index each Step 4 chapter opens with — keep that under ~15k tokens; a rare case goes in rare/, not a chapter
│   │   ├── bodies/                 #   complete instruction sets for spawned subagents (read by path);
│   │   │                           #   design-brief.md = the Step 2.5 design gate's brief, the one planning doc a human reads
│   │   │                           #   fix-round.md = the one body of every Step 4 code-fix round (per-slice 4c, 4c, the 4e.5 fix): it holds every
│   │   │                           #   rule a fix follows, so a fix prompt passes paths, MODE and MARKER and embeds no fix rule (only the Safety-Net Rule)
│   │   ├── references/             #   security-verification.md — the ONE definition of the final check's security pass (what a security rule is,
│   │   │                           #   what the verification looks for, what a proving test is, the two fix rounds); bodies/final-check.md runs it,
│   │   │                           #   implementer bodies read §1 and §3, completion copies §5's table;
│   │   │                           #   second-model-review.md — the ONE definition of who runs a review (a second model family via
│   │   │                           #   its CLI, marked fallback to the Claude reviewer agents); phase chapters point to it, never restate it;
│   │   │                           #   test-integrity.md — the ONE definition of a real test and of the reviews' Test Integrity Lens
│   │   │                           #   (implementer bodies read §1; code review and slice review run it; fixers follow §7;
│   │   │                           #   §8 = the scratch copy every mutation is made in, by every body);
│   │   │                           #   severity.md — the ONE definition of how a review rates a finding it judges (impact × reach: a contrived case is LOW;
│   │   │                           #   `Trigger:` + `Impact:` on every HIGH/MEDIUM; a new finding in a later final-check round blocks only when severe in normal use);
│   │   │                           #   fixed-severity lenses keep theirs; the spec panel, spec review, code/slice review and final check read it (security-verification §2 defers to it);
│   │   │                           #   fit-lens.md — the ONE definition of the reviews' Fit Lens (fit and size: match, reuse, smaller, next change;
│   │   │                           #   a file outside the brief's footprint is a finding — a new file counts only when the brief names it; MEDIUM for a new file, layer or duplicate helper;
│   │   │                           #   §4 = fixers remove or merge, never add, and report net lines): code review, slice review, fixers;
│   │   │                           #   tracing-lens.md — the ONE definition of the reviews' trace check (slice review,
│   │   │                           #   code review, and the 4e.5 final check read it; never restate it in a body);
│   │   │                           #   state-model.md — the ONE definition of a feature's state model (brief draws it, spec maps moves to REQ/EDGE,
│   │   │                           #   implementer tests each move, the State Check in slice review, code review, 4e.5); no gate — a spec without `### State model` has none;
│   │   │                           #   hostile-input.md — the ONE definition of how a reader of input the code does not control is built and when its
│   │   │                           #   guards are tested (the SPEC decides what is accepted); planning writes the spec's `### Input Boundaries` from it, and the spec review,
│   │   │                           #   spec fixes, implementers and every fix round get it as HOSTILE_INPUT;
│   │   │                           #   the brief's `Inputs it does not control:` line names the boundaries;
│   │   │                           #   spec-reading.md — the ONE definition of how an implementer reads the SPEC (by section and id, never whole;
│   │   │                           #   the sections holding security rules, state model, deviations and deferrals always read); passed as SPEC_READING to every implementation spawn;
│   │   │                           #   evals.md — the ONE definition of evals (the two kinds, the cases, the eval run, the reviews' Eval Check in §7,
│   │   │                           #   sign-off in §9): implementer bodies, the three reviews above, completion, and the phase chapters read it, never restate it
│   │   ├── templates/evals/        #   what an application's eval run is rendered from (Python only): run.py, task.py, test_eval_checks.py.
│   │   │                           #   An application's evals/run.py stays equal to run.py.template apart from three placeholders — a review checks that,
│   │   │                           #   so what one application needs goes into its task.py or checks.py, never into the template for its sake
│   │   └── scripts/                #   migrate-records.py — one-off move of a pre-4.7.0 repo's SDD/orchestration/ and SDD/reviews/ into SDD/.records/ (dry run unless --apply; never commits);
│   │                               #   snapshot.py — saves the working tree as a commit no ref points to, before a fix round and before its re-review;
│   │                               #   `snapshot.py scratch` copies it outside the repo for a mutation check (test-integrity.md §8);
│   │                               #   second-model-review.py — settles the cycle's reviewer, writes a review step's prompt file (`prompt`, holding the
│   │                               #   reviewer preamble's one copy), and runs one review step on codex (the only second model);
│   │                               #   tier-mirror.py — mirrors a feature's tier plan to BB tasks via the `bb` CLI;
│   │                               #   growth.py — measures a feature's growth (source/test lines added — data files and plugin-template lines left out and named — new files, new files the brief does not name)
│   │                               #   against the design brief's `## Growth budget`, leaving out the cycle's own SDD root; run at the slice pause and at 4h (stops over 1.5×);
│   │                               #   ledger.py — the defect ledger's only reader and writer (an application's committed SDD/defects.jsonl
│   │                               #   + SDD/defects-setup.json; add, reviews, close, lookup, summary; fields and review shapes in its docstring).
│   │                               #   Not the learnings ledger (removed in 4.6.0) — always say "defect ledger". Written at the design gate's
│   │                               #   approve (a bug fix's escape line) and at 4i; sdd-lite writes it on a bug-fix brief's approval and at close-out; read by the 2.5a lookup
│   │                               #   trace-tree.py — renders a trace run's span file as the paths to each LLM/external call and call counts (--full: call trees)
│   │                               #   (loads observability-init/scripts/check-span-file.py by path — keep both in step)
│   │                               #   (tests: python3 -m unittest discover -s scripts/tests — they include test_eval_runner.py, which
│   │                               #   renders templates/evals/python/run.py.template and runs it; change the template and that test together)
│   ├── ai-agent-security-review/   # OWASP AI-agent control catalog (vendored) +
│   │                       #   standalone review; sdd-flow reads the same catalog
│   ├── prompt-doctor/          # ten-component agent-prompt diagnosis (catalog in references/)
│   ├── rephrase/               # restates an end-of-work report as Done / Pending / Blocking / Next
│   ├── show-me/                # user-invoked: explains the current topic visually (call/file/component trees, diffs, Mermaid, one HTML page);
│   │                       #   adapted from humanlayer/skills (THIRD-PARTY-NOTICES.md) — the views are upstream's, the HTML placement (BB inline-vis, else OS temp) is ours;
│   │                       #   sdd-flow names it at the design gate and the stop after the spec (3g) — a reminder, it never runs it
│   ├── simplicity-challenge/   # user-invoked: cuts a proposal down before it is built (function + structure); `--brief <path>` marks cuts
│   │                       #   against an approved design brief (sdd-flow's stop after the spec, 3g, prints the command with it);
│   │                       #   references/tiers.md is the plugin's ONE tier standard (tiers, floor, cut tests,
│   │                       #   tier-plan template) — anything that works in tiers reads it, never restates it
│   ├── worth-building/     # user-invoked: asks whether the work should be built as planned at all — six questions
│   │                       #   (kill test, ceiling, ratio, what a user sees, rule or code, budget and tripwire) and one
│   │                       #   verdict (proceed / reorder / shrink / stop); references/questions.md is the standard,
│   │                       #   references/worked-example.md the case it came from. Run before simplicity-challenge;
│   │                       #   sdd-flow names it at the design gate and after a plan's first slice — a reminder, it never runs it
│   ├── improve-codebase-architecture/  # user-invoked survey of existing code for deepening candidates;
│   │                       #   references/codebase-design.md is the plugin's ONE depth standard
│   │                       #   (sdd-flow panel-specialist §4.5 + planning.md mirror it — change together)
│   ├── observability-init/ # user-invoked, once per application, never during an sdd-flow cycle except at its design gate (Step 1; never a re-plan's): installs the tracing
│   │                       #   foundation from templates/ (Python only) and proves it on the app;
│   │                       #   foundation includes a hook that records every call to the app's own functions (Python 3.12+),
│   │                       #   the arguments of a call that failed (off with TRACE_FAILURE_VALUES=off), and a trace lookup
│   │                       #   (scripts/trace_lookup.py in the app: a real request's trace from Opik as a call tree — eval-harvest reads through it);
│   │                       #   references/tracing.md is the plugin's ONE tracing standard — sdd-flow reads it when a
│   │                       #   cycle's `tracing` gate is on, never restates it
│   │                       #   (tests: python3 -m unittest discover -s scripts/tests — the hook test is skipped without
│   │                       #   Python 3.12 + opentelemetry-sdk; to run it, from the skill's directory:
│   │                       #   uv run --python 3.12 --with opentelemetry-sdk python -m unittest discover -s scripts/tests)
│   ├── defect-ledger/      # user-invoked: the owner's way into an application's defect ledger (report, lookup, log) and the
│   │                       #   monthly report-only `bb automation` commands the owner runs; reads and writes only through sdd-flow's ledger.py
│   ├── eval-harvest/       # user-invoked, after a tier is used: answers marked wrong in Opik → invented, user-approved eval cases in
│   │                       #   SDD/flow/HARVEST-*.md + a tier-plan Feedback line; never writes evals/ or code. How the next cycle settles each case
│   │                       #   (adopt / defer / drop, per case) is evals.md §2 — phases/design-gate.md derives HARVEST, design-brief.md rule 12 decides
│   ├── retro/              # user-invoked development-cycle retrospective (environment, not code);
│   │                       #   scripts/session-digest.py reads session transcripts across /clear
│   │                       #   (tests: python3 -m unittest discover -s scripts/tests)
│   ├── sdd-lite/           # user-invoked light alternative to sdd-flow: interview → one-page brief (SDD/briefs/, the one gate) →
│   │                       #   build in the main conversation → one Codex review of every change (one check of fixes, no more) → ADR (cross-cutting-adr), glossary, tier-plan line.
│   │                       #   No subagents and no process records; reads sdd-flow/references/test-integrity.md §1, simplicity-challenge/references/tiers.md → Beyond the request,
│   │                       #   and for a risky change security-verification.md §3 + test-integrity.md §8 (scratch copy via sdd-flow/scripts/snapshot.py) by path;
│   │                       #   its brief's `## Builds on` names the code a change extends and every new file (the light form of fit-lens.md §5)
│   ├── sdd-core/           # user-invoked middle path (5.21.0, from proposals/sdd-core-2026-11-28.md): interview → two-page brief (SDD/briefs/, `Flow: sdd-core`) →
│   │                       #   optional early trial → one fresh session per slice (build, Codex review, one check, gate, local commit, pause) → end review → close-out.
│   │                       #   No subagents. SKILL.md (loop, stops, progress.md, resume), steps/, references/review.md (what Codex reads), when/ (read only when the
│   │                       #   brief calls for it). Calls sdd-flow's scripts and eval templates in place, never copies; never uses second-model-review.py's `prompt`.
│   │                       #   Its short rules on tests, severity, fit, hostile input, security, evals, tracing and states are deliberate second versions of
│   │                       #   sdd-flow's references (the proposal's section 8 lists them): a fix in one may be needed in the other.
│   │                       #   core-size.txt + scripts/tests/test_core_size.py: the size ratchet (core ≤ 51,200 bytes, when/ ≤ 24 KB, never above `main`);
│   │                       #   it may shrink, not grow — raising a number is the owner's decision. A new stop or record needs the owner's yes.
│   │                       #   adhoc-compact, continue and the three phase compact commands check for an open sdd-core build first — change one, check all five
│   ├── cross-cutting-adr/, improve-claude-md/,
│   │                       #   bb-worktree-init/, worktree-merge/
└── README.md
```
`sdd-flow` is the flow's single source of truth: the orchestrator (main conversation) spawns one subagent per step, passing each its body file BY PATH (never embedding content). `SKILL.md` states three rules that every edit to a body or phase file is checked against: a body's only inputs are the paths in its prompt (it never lists a folder to find them, never commits, never writes a stop note beyond the two it is allowed); only the orchestrator declares a phase done, and every stop that waits for an answer has a halt block, a resume rule in `phases/rare/resume.md`, and a row in the diagram; and every slice state change, stop, and commit has an owner in `phases/implementation-per-slice.md`'s owner table. Spawned subagents must not themselves spawn or invoke slash commands/skills (one-level nesting) — every body is pre-adapted for inline execution. NOTE: this was a platform limit on Claude Code ≤2.1.171; since 2.1.172 (2026-06-09) the platform allows nesting to depth 5, but the flat design is retained deliberately — do not refactor toward nesting without reading `proposals/nested-subagents-analysis-2026-06-12.md`. The other skills are invoked by the user (or `sdd-flow`) at decision points. `ai-agent-security-review` is dual-use: a standalone review, and the canonical control catalog that `sdd-flow` reads at three `agent_security:`-gated hook points (Step 3c panel value, Step 4b code-review lens, and the abuse cases the 4e.5 final check verifies). `observability-init` is tied to `sdd-flow` the same way: its tracing standard and the `SDD/OBSERVABILITY.md` it leaves in an application are what a cycle's `tracing` gate (whether the record exists is checked when the design brief is approved; the gate is decided once at 3c, recorded as `## Gates - tracing: <on|off>, evals: <on|off>`) switches on — the planned call graph in the spec, the implementer's tracing step, and the Tracing Lens in the slice review, the code review, and the 4e.5 final check. With the gate off a cycle must behave exactly as it did before 3.8.0. The same record is what the `evals` gate (3.12.0) needs, decided on that same line for a feature with a model in it: the spec's `### Evals` cases, the implementer's eval step, the orchestrator's eval run of record before each review, the Eval Check in the slice review, the code review, and the 4e.5 final check, and sign-off at the commit checkpoint (4h) — the one reason that checkpoint stops. As of 4.0.0 there are no supervised/autonomous modes and no stop-skipping flags: a stop exists only for a decision of the owner's. With that gate off a cycle must behave exactly as it did before 3.12.0.

## How It Works

1. Commands are markdown files containing prompts; users invoke them via `/command-name`.
2. Skills are invoked through the Skill tool when their description matches the task.
3. SDD, PACE, and agent-engineering each register a `SubagentStop` hook that runs `hooks/log_subagent_call.py` to capture subagent transcripts. (If both `sdd` and `agent-engineering` are installed, subagent stops are logged twice — harmless duplicates.)
4. Model routing (sdd commands): Research uses Opus; Planning/Implementation use Sonnet. pace's `continue` only recommends a model by work type. In `agent-engineering`'s `sdd-flow`, routing is carried by shipped agent frontmatter — `sdd-workhorse` and the `sdd-spec-*-specialist` agents are Sonnet; `sdd-critical-reviewer` is Opus. These run `sdd-workhorse` with a per-spawn `opus` override: the design brief (Step 2.5), the spec (3a), every spec and code fix, the early trial, and the implementer (4a, whole-feature chunks and per-slice). A step handed off mid-way is finished by the agent type, with the override, that began it (`phases/rare/handoff.md`). As of 3.9.0 the review steps do not use that routing first: each is run on a second model family through its CLI (`skills/sdd-flow/references/second-model-review.md`), and the reviewer agents are the marked fallback.

## Development

- **Add a command**: drop a markdown file in the plugin's `commands/`. Filename → command name.
- **Add a skill** (agent-engineering only): create `skills/<name>/SKILL.md` with frontmatter (`name`, `description`).
- **Bump a version**: update both `<plugin>/.claude-plugin/plugin.json` *and* the matching entry in `.claude-plugin/marketplace.json`. They drift easily — check both.
- **Hooks**: Python 3.9+ (uses `dict[str, Any]`). Read JSON from stdin.

## Key Design Principles

- **Context budget**: `sdd` and `pace` target <40% context utilization via compaction commands.
- **Markdown is the program**: command/skill files ARE the functionality.
- **Phase artifacts**: each phase writes outputs the next phase consumes (under `SDD/`).
- **agent-engineering composes**: its skills slot into other workflows (notably `sdd-flow`) rather than running standalone.

## Plugin Installation

```
/plugin install https://github.com/pablooliva/claude-plugins sdd
/plugin install https://github.com/pablooliva/claude-plugins pace
/plugin install https://github.com/pablooliva/claude-plugins agent-engineering
```

See `plugin-installation-scope.md` for system-wide vs project-level installation.
