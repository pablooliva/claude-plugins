# Tracing — when the brief says `Tracing: on`

`SDD/OBSERVABILITY.md` holds the trace run's command, its span file, its env file and the entry-point test. Nothing here installs tracing; `/observability-init` does, started by the owner.

**In the brief.** `Calls to trace` has one line per new entry point with the most model calls one request may make, and one per new model call or external call. Write nothing for own functions.

**Building.** Follow `CORE/../observability-init/references/tracing.md` → *Adding code to a traced application* (that section only). The entry-point test stays green. A call no test can drive for real: say so at the pause.

**The trace run,** before each review of a slice or feature with such a line, and again after a fix that touches a traced call, before the check: run the recorded command after the suite, then

`python3 FLOW/scripts/trace-tree.py <span file> [<every env file the record or that command names>] --out RECORDS/trace-<n>.md` (`<n>` new each time)

Exit 0 or 1 is rendered (1: its capture-policy scan found something: a finding to fix). 2, or no fresh span file: fix it once; still so, tell the reviewer "trace run not read". Give the reviewer the path; never read or paste the span file itself, which can hold what users typed. `Verified:` names `trace` only when rendered on that tree.

## For the reviewer

Compare the brief's `Calls to trace` with the tree, and only those:
- each named entry point, model call and external call is there;
- the most model calls seen in one request of an entry point is within its maximum. Over it is a product finding;
- a path the run did not exercise is named as unchecked, not a finding;
- the capture-policy scan found nothing. A value it caught that must not be recorded is a security finding.
