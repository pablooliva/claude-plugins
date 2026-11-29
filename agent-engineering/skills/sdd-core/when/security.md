# Security rules — risky work with `S` rules

## Building one

A rule holds on every path a user or another system can reach, so find them all first: every entry point, and for each the five attempts:

- **respelling** — case, Unicode or URL encoding, `..`, a link, an alias, a second field meaning the same;
- **error path** — a dependency fails, a parse fails, a timeout fires, an exception is caught and passed over;
- **unset setting** — a check that is skipped, or allows, when its setting is empty;
- **missing configuration** — an absent file, key or allowlist, an unsafe default;
- **echoed value** — upstream error text, internal names, paths, keys or another's data returned or logged.

Put the guard where every path passes it, rather than one guard per path.

## Proving it

Each rule gets a test per path that drives the real entry point with the adverse input really present and asserts the refusal the brief states. Then one guard-removal proof per path:

1. `COPY=$(python3 FLOW/scripts/snapshot.py scratch)`. Never mutate the working tree.
2. **Show the test runs the copy's code:** break one line the suite certainly covers, in the copy, and see a failure. No failure: the tests import the repository's code (an editable install, a virtual environment); point them at the copy (`PYTHONPATH="$COPY/…"` or a fresh environment) and try again. Restore that line.
3. Take out or neutralise one guard. Run the test in the copy: it must fail, for the reason the rule gives — not an import error.
4. `rm -rf "$(dirname "$COPY")"`. One line per proof in `RECORDS/proofs.md`, under `## Security proofs`:
   `S1 <file>:<symbol>: <what was removed> → <failing test id>; run in a scratch copy, shown to import it`

A guard edited after its proof is proven again. A rule with no path that can be tested from here: say so at the pause, never claim a proof.

## For the reviewer

- **A slice:** for each `S` rule of the slice, try the five attempts above from every entry point; each path on which it does not hold is one finding, `Kind: security`, rated by the table (a path a caller can reach is severe, normal use: HIGH). Check each proof line: the guard and test exist, the test drives the real entry point, and the removal would fail it. A rule with no proving test is a test finding, HIGH. A test that exists with no proof line is MEDIUM.
- **The whole feature:** every `S` rule again, looking for **another path** — one a later slice opened, an entry point the slice did not name.
- Make a mutation only in a copy outside the repository, as in *Proving it*; use your own.
