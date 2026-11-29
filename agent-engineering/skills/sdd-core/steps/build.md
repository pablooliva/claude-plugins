# Steps 5–7: build, review and end one slice

One slice per session. Read `SKILL.md`, the brief, `progress.md`, this file, the code, and the `when/` files the brief calls for. Set `Slice <n>: building, base <HEAD>`.

## Build

Case by case, running the tests as you go. Before a case's first edit write it and the files it may touch under `Next:`; after it, mark it done.

- **Extend before adding.** Extend what `Builds on` names or the module the change lands in; reuse its helpers and fixtures; match its style, naming and layering. A new file is one the brief names. No option, layer or hook for a later slice or tier. No fallback that hides a failure, no check whose result is ignored, no specific error re-raised as a vague one.
- **Stay inside the brief.** Open choices: `SKILL.md`, *The brief decides*; note each in `Notes:` for the pause. Glossary names in code and tests.
- **Security rules:** `CORE/when/security.md`. **Evals / calls to trace:** `CORE/when/evals.md`, `CORE/when/tracing.md`.

### Tests

Each C, F and S of the slice gets a real test; what no case names gets none. A test is real when:

1. its expected value comes from the brief — never from running the code, and never computed with the code's own formula;
2. it fails when the behaviour is broken — not merely "something was returned" or "a mock was called";
3. it runs the code that holds the logic, from the entry point the case names. A stand-in replaces only what is outside the application (network, another service, clock, randomness, a paid call). What reaches stdout, stderr or the exit code is checked on a real subprocess.

Assert the outcome, not wording or private structure. Never weaken, skip or delete a failing test to get green, unless the approved brief drops the behaviour it covers; never make the code recognise a test. An existing test that must change goes in `proofs.md` as one line under `## Test changes`: the test, what changed, the brief line that requires it. A state move's test starts in the from-state; for a forbidden move it tries each way the code offers and asserts the state unchanged and the stated refusal.

### Input the code does not control

For each new reader (arguments, environment, files and names, another tool's output, a reply, a model's answer, stored records). These say how it is built; the brief says what it accepts. Never apply one to an existing reader where it would change input that works today.

1. Split and trim exactly where the format says (`splitlines()` and bare `strip()` do more); never trim a path.
2. Match names by equality or an anchored full match, never a prefix or glob.
3. "None" only from the exit status the tool documents for it; any other failure is an error.
4. Decide symlinks on purpose: refused in a new reader when the brief is silent, or resolved, checked inside its folder, and the resolved path used. Two inputs that can name one file are compared by resolved path before anything is written.
5. Every exception at the boundary (missing, empty, a folder, bad encoding, malformed, duplicate key, depth or digit limits) ends in the brief's outcome, never a traceback; where the brief is silent, one clear error and a failing exit.
6. An error names the field, rule and place, never the rejected value or an exception's text. A name you must show has its control characters escaped.
7. Write to a temporary file in the same folder, then rename. Hold a lock where two runs can update one file.

## Review

1. Whole suite and `Checks:` pass; the trace run and the eval run of record, if the slice touches them (their files).
2. `CORE/references/review.md` → *Running it* with *A slice*; output `REVIEW-SLICE-[###]-[name]-<n>.md`, range from the slice's base; `Read also` every `when/` file the slice used, with its proofs, results or tree.
3. Check each HIGH and MEDIUM against the code, then fix it: a test that fails without the fix for a product finding; only removing or merging code for a fit finding. A finding that is wrong is declined with its reason; LOWs are listed. Snapshot before the first fix and after the last; both go in `progress.md`.
4. Suite, checks, and the affected eval or trace run again. Then **one** check of the fixes (*The check*, output `…-<n>-check.md`); none when nothing was fixed or declined.
5. An open HIGH after it: S4 at the gate. An open MEDIUM is listed. After an S4 `fix`: one fix, one check more (next free `-check<N>`).

## The gate, in this order

Finish one step, its owner's reply included, before the next. A code edit at any point goes back to 1. Record each result (`SKILL.md`, *Gate results*).

1. **`Try it`.** Run each step that is local, free and needs no person: scratch output outside the repository, five minutes a command. A step that calls a real model or paid service, or that you cannot tell, is left to the owner. A result unlike `You should see` is a product finding: fix it and have the fix checked before the commit; still unlike it, S4, where `accept` is possible. One fix, one check (next free `-check<N>`; the prompt states what was seen); a HIGH open after it goes to S4. An accepted mismatch is recorded with its `Try it` line and not raised again while both stand. The same at close-out.
2. **S4** for each HIGH still open, from either the review or `Try it`, except one the owner already accepted (it stays `open` for the ledger).
3. **Growth.** `python3 FLOW/scripts/growth.py --base <feature base> --brief <brief>`. Exit 0 and `Over budget: yes` → S5. Exit 0 and `Over budget: no` → go on. Any other exit, or neither line: nothing was measured; repair the command or the budget's lines and run it again. The file count only informs.
4. **Green.** Suite and `Checks:` on this code (SKILL.md, *Nothing is committed red*).
5. **Ledger.** One call when the chain is settled; `files` in order, paths from the root, only those this slice produced and counted:

   ```
   python3 FLOW/scripts/ledger.py reviews --root . --kind slice --input - <<'JSON'
   {"feature": "[###]-[name]", "files": ["<review>", "<check>"], "classes": {"F1": "<class>"}, "checks": {"F1": "<test or rule added>"}}
   JSON
   ```

   `classes`: from the `classes` list of `SDD/defects-setup.json`, read as data; left out when none fits or there is no file (stored `unclassified`; name it in the report). `checks`: for a finding the chain ends fixed. A refusal or a `not written` line goes in the pause message and never stops the commit. No review counted (an S4 `accept` of "not reviewed"): no call.
6. **Brief and commit.** What the owner decided goes in the brief. Record the file to keep (the latest counted one). Commit the slice's files, the brief, and the ledger files: `slice <n>`, `Verified:`. Then prune: delete this slice's other review files, prompts, logs, return and exit files, void copies and SDD copies, and all eval results but the latest run of record.

## S3 — the pause

> Slice 2 of 3 is done and committed. Try it: … You should see: … I ran: … It printed: … Left for you: … Review: H/M/L, what was fixed, what is listed. Choices made for you: … Growth: [`growth.py`'s lines, plainly]. Evals: … Reply with what to change, or start a fresh session and run `/sdd-core continue 007`.

At the first pause, if slices remain, two optional one-line reminders, never run, waited for or recorded: `/worth-building recheck`; `/simplicity-challenge <brief>` for the slices not yet built only (cuts go to S1).

A reply to change something: within the brief it is a new slice added to it (say so; the next number); beyond it, a new revision and S1.
