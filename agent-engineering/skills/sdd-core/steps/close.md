# Steps 8–9: end review and close-out

A fresh session. Read `SKILL.md`, the brief, `progress.md`, this file and `references/review.md`.

## 8. End review — two or more slices, or risky work

1. Suite and `Checks:`; the eval run of record and the trace run, if the brief has them.
2. `references/review.md` → *Running it* with *The whole feature*; output `REVIEW-[###]-[name].md`, range from the feature base. Risky: pass `proofs.md`.
3. Fixes, snapshots, suite, one check (`REVIEW-[###]-[name]-check.md`) and S4 exactly as a slice's review (`steps/build.md` → *Review*; read it and *The gate*).
4. Ledger: the same call with `--kind feature` and these files, made in step 9 before the commit. A slice's line already in the ledger as open and fixed here is closed by its id: `ledger.py close --root . --input -` with a quoted heredoc holding `id`, `where` (as in the line) and `check_added` (the test or rule, or `none`). A refusal goes in the report.

## 9. Close-out, in this order

Only when every slice of the brief has its commit; else the next slice. First set the line `Close-out: open, base <HEAD>` in `progress.md`, and before each step the files it may touch under `Next:`; check each output before writing it. A code edit at any point gets one check (next free `-check<N>`; none for an approved cut's removal) and sends this back to 1, a new S6 included.

1. If code changed since the last slice commit: the affected `Try it` steps, then S4, then growth and S5, as in `steps/build.md` → *The gate* 1–3.
2. Suite and `Checks:` green on this code.
3. A tier: `sync --in-review` (`when/tiers.md`).
4. Judged evals: S6, a rejection included (`when/evals.md`).
5. **Records that last.** `cross-cutting-adr` for each entry under `Decision records to write` (its Trigger E: pre-approved); a binding decision that is not listed is shown to the owner in the report, not written. Glossary terms (`SDD/UBIQUITOUS_LANGUAGE.md`). The tier plan (`when/tiers.md`). User docs. Ledger: the end review's lines; a bug fix's `close` (`when/bugfix.md`). Brief: `Status: shipped [date]`, its `Trial:` and accepted faults current.
6. Commit all of it, the end review's fixes included: `close-out`, `Verified:`.
7. A tier: `sync --shipped`.
8. Delete from `RECORDS` everything but the latest counted review of each slice and of the end review; `progress.md` is deleted too, last. (Those kept are for `/retro`; step 1 of the next sdd-core build in this checkout deletes those of shipped briefs.)

## Report

Short: what was built; tests, checks; reviews by H/M/L and what is listed or accepted; what the owner was left to try; records written (ADRs, glossary, ledger ids, refusals, findings left `unclassified`); growth; not done. Not reviewed or not proven is said plainly.

Optional reminders, one line each, never run, waited for or recorded:
- `/retro` — proposes what would stop this build's mistakes from coming back; transcripts expire after 30 days by default.
- A tier, Opik, and a `Trace lookup` row in `SDD/OBSERVABILITY.md`: `/eval-harvest`, after wrong answers from using the shipped tier have been marked in Opik and where the application's rules allow reading them; a next tier in sdd-core only lists harvested cases as waiting.
- No `SDD/OBSERVABILITY.md`, and the finished application is Python with something to trace (a server, scheduled job, queue consumer, or a command that calls another system): *This application has no tracing, so a failed request can't be looked up afterwards. `/observability-init` installs it.*
