# Tiers — when the brief has a tier

The standard is `CORE/../simplicity-challenge/references/tiers.md` (read whole at step 1). The plan `SDD/flow/TIERS-[feature-name].md` is the record; the BB board is its copy.

**In the brief.** One tier per brief; nothing is built ahead for a later one. A first tier creates the plan, a later one updates it, at step 2: this tier's row `in progress`, `Built in` the brief's file name; its sketch becomes what it will do; every deferred behaviour has a `DEFER` row with how it fails loudly; `Left out` in the brief names the same. Keep the table's four columns and row order; never fill the `Task` column by hand; never delete Feedback notes.

**A next tier** starts with `/sdd-core <feature> tier N`: run `feedback` first, then read the plan. Its Feedback notes and the shipped brief are part of the request; sketches are re-decided from them. A tier shipped by sdd-flow may be followed by one here.

**The board — four points,** each `python3 FLOW/scripts/tier-mirror.py …`:

| When | Command |
|---|---|
| a next tier, before the interview | `feedback <plan> --tier N` (N: the tier being started; comments are left on its task) |
| on `approve`, before the approval commit (new task keys go into it) | `sync <plan> --active N --brief <brief>` |
| before S6 (with no judged evals, at its place in close-out) | `sync <plan> --in-review N` |
| after the close-out commit, which holds the tier's `shipped` row | `sync <plan> --shipped N` |

If `sync --shipped` writes a key into the plan only then, commit the plan alone (`tier keys`, `Verified: none`); put `Next: sync --shipped` in `progress.md` before it, so an interrupted one runs again (it repeats safely).

**It never holds the build up.** Exit 3 (no BB) or 1 twice (a failed `bb`): say it in the next message and go on. Exit 2 (a malformed plan): correct the plan once; still refused, say it.

**At close-out:** the row becomes `shipped [date]`, `## Tier N` says what to look at when using it, and behaviour left out during the build gets its `DEFER` row.
