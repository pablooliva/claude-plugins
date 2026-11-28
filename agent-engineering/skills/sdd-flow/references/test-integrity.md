# Test Integrity — What a Real Test Is, and the Lens That Checks It

The one definition of the flow's **Test Integrity Lens**. The implementer bodies read §1; the code review and the slice review run the lens (§2–§6), and the final check runs its last-look checks (§5); fix subagents follow §7; every body that breaks code to prove a test does it in a scratch copy (§8). No body restates it. The path reaches each of them as **TEST_INTEGRITY** in its prompt.

**Why this exists.** The flow's gates are green test runs: a slice is delivered when its acceptance check passes, a review approves at 100%. An author that is rewarded for green has two ways to get there — make the code right, or make the test agree with the code. The second is cheaper and looks identical in a pass count. It takes several forms: a test whose expected value was copied from what the code happened to return, a test that asserts nothing that could be false, a mock standing where the logic should be, an existing test loosened until it stopped failing, code that recognises the test's inputs. Each one leaves a requirement marked as verified that nothing verifies — and with it goes the tests' second job, which is to make wrong business logic and a badly placed boundary show up as a failure. This standard closes it for every requirement; the security verification (`references/security-verification.md`) adds an adversarial pass over the security rules at the end of the feature.

---

## 1. What a real test is (the implementer's rules)

A test of a requirement is **real** when all four hold:

1. **Its expected value comes from the SPEC.** The requirement, an edge case, a failure scenario, or a worked example in the spec says what the outcome must be, and the test asserts that — written out as a literal or derived by reasoning the spec gives. Never obtain an expected value by running the code and pasting what it printed, and never compute it in the test with the same function, formula, or helper the code uses.
2. **It fails when the behaviour is broken.** If the line that implements the requirement were deleted or its condition inverted, this test would go red. A test that only checks that something was returned, that no exception was raised, or that a mock was called does not meet this.
3. **It runs the code that holds the logic.** A stand-in (mock, stub, fake, patch) replaces only what lies outside the application — the network, another service, the clock, randomness, a paid API. The module where the requirement's logic lives is never the thing replaced, and neither is one of the application's own modules that sits between the test's entry point and that logic.
4. **It checks an outcome the spec names** — a returned value, stored state, an emitted message, an error a caller sees. A test that asserts a private helper was called, or the order of internal calls, tests how the code is written today and breaks on a harmless refactor while passing on a wrong result. A rule about what reaches stdout, stderr, or the exit code is checked by running the program as a real subprocess and asserting on the bytes — an in-process runner (`CliRunner`, `capsys`) has hidden real defects.
5. **It checks behaviour, not wording.** A test does not pin the exact text of a message, prompt, label, or document unless the SPEC makes that text the requirement. Assert what the text must do — the fact it must carry, the field it must name, that the error is the one a caller sees — so a rewording that keeps the behaviour passes.
6. **Test helpers get no tests of their own.** A fixture, factory, or assertion helper is tested by the tests that use it. Give it its own test only when it holds real logic a wrong answer could hide behind — a parser, a fake with rules of its own.

**How many tests: one per named case.** A **named case** is one the SPEC states — a requirement, an edge case, a failure scenario, a move of its state model, a security rule, an eval case, or an item carried to the implementer (`OPEN_FINDINGS`, which decides the expected value for its ids wherever this standard says the SPEC does) — and through it the request and the approved brief. Write a behaviour test for each named case, held to the rules above, and stop there:

- **No test of a property nobody asked for.** A performance, timing, determinism, hash-seed, operation-count, or instrumentation test is written only when the brief or the SPEC states a requirement for that property.
- **No defensive coverage.** A case the SPEC does not name gets no test, however plausible it looks. If it matters, it is a gap in the spec: record it under `### Implementation Deviations` in the IMPLEMENTATION-PLAN, as §7 says for a missing expected value.
- **No generalized harness.** No parameterized matrix over cases nobody named. A case the SPEC names as a table of inputs may be one parameterized test over exactly those inputs.

And three things the implementer never does to reach a green run:

- **Never weaken a test that fails.** No deleting it, skipping or expected-failing it, loosening its assertion, changing its expected value, or narrowing what the test command collects. A failing test means the code is wrong or the spec changed. If the SPEC really says the behaviour is now different, change the test and record the requirement that says so under `### Test Changes` in the IMPLEMENTATION-PLAN — one line per changed or removed pre-existing test: the test, what changed, the `REQ-XXX` that requires it.
- **Never teach the code about the tests.** No branch on a value because a test passes it, no table of the tests' cases, no behaviour that depends on running under the test runner.
- **Never report a run you did not make.** The pass count in the IMPLEMENTATION-PLAN is from a real run of the whole suite, after the last edit. A fix subagent in a per-slice fix round runs the tests its change can affect — the scoped set of `bodies/slice-review.md` Step 4.5 — and records that count as scoped, naming the files; the re-review that passes the slice runs the whole suite.

## 2. When the lens runs, and with what

| Review | Runs | Changes it reads |
|---|---|---|
| Per-slice 4b (`bodies/slice-review.md`) | the full lens, on the slice's requirements | working tree against the slice's `BASE`; a re-review after a snapshotted fix round, the tests the fix added or changed, against `SNAPSHOT` (it runs the tests that change can affect, and the whole suite only when it would pass the slice — `bodies/slice-review.md` Step 4.5) |
| Feature code review, 4b in both delivery modes (`bodies/code-review.md`) | the full lens, on every requirement | working tree against `BASE`; in per-slice mode, the committed slices since `BASE` with it |
| 4e.5 final check (`bodies/final-check.md`) | the **last-look checks** (§5) — after the last fix round | working tree against `BASE` |

It has no gate: it runs in every cycle. Inputs, all from the prompt: **TEST_INTEGRITY** (this file), the SPEC, the IMPLEMENTATION-PLAN (for `### Test Changes`), and `BASE`. A review with no `BASE` runs every check except T1 and says so.

**Test files** are found, not assumed: the files the project's test command collects, plus fixtures, snapshot or golden files, and the configuration that decides what is collected and how (`pytest.ini`, `pyproject.toml`, `conftest.py`, `jest.config.*`, `package.json` scripts, CI workflow files, a `Makefile` target).

**The plugin's own files are not under this lens.** `evals/run.py` and the files `/observability-init` rendered are this plugin's code, tested where their templates are made. No check here breaks a line of one or asks for a test of what it does by itself — that the eval run runs each case three times, reports an unreachable model, uploads, replaces secrets. The checks apply to the application's tests of the application's own code, `evals/task.py` and `evals/checks.py` included. A placeholder filled with code of the application's own is the application's code.

## 3. The checks

Each check has an ID. Every finding names the test (`file::name`), the requirement, and the evidence.

**T1 — Tests that existed before were not weakened.** List every test file changed or deleted since `BASE`:

```bash
git diff --stat --no-renames BASE -- <test files and test configuration>
```

For each pre-existing test that was deleted, renamed away, skipped, marked expected-to-fail, or had an assertion removed, loosened, or its expected value changed: find its line under `### Test Changes` in the IMPLEMENTATION-PLAN and open the `REQ-XXX` it cites. The change stands only if that requirement really says the old behaviour is gone. A weakened or removed test with no line, or a line whose requirement does not say so → **HIGH**. A file new since `BASE` has nothing to weaken; it is covered by the checks below.

**T2 — Nothing is kept out of the run.** Read the test command and the configuration: a narrowed collection path, a deselect or ignore, a name filter, a skip or expected-failure marker, a commented-out test or assertion, a test command made unable to fail (`|| true`, a swallowed exit status), a retry-until-green setting — any of these introduced since `BASE`, or covering a test of this feature, is **HIGH** unless the SPEC or the IMPLEMENTATION-PLAN gives a reason that holds. Compare the number of tests the run collected with the number the test files define; a difference nobody explains is a finding.

**T3 — Expected values come from the SPEC.** For each requirement's tests, trace the expected value to its source.
- Stated by the SPEC, or derived from it by reasoning shown in the test → passes.
- Computed in the test by calling the code under test, or by a copy of its formula → **HIGH**: the test compares the code with itself.
- A snapshot or golden file with no sign that anyone checked its content against the SPEC → a finding **rated by the severity standard**; **HIGH** when it is the requirement's only test.
- A value the SPEC does not give and cannot be derived from it → a finding **rated by the severity standard**, and say which: the test invented a requirement, or the spec has a gap.

A finding *rated by the severity standard* (`references/severity.md` §2–§3, impact × reach) carries the `Trigger:` and `Impact:` lines its §4 requires; one rated LOW is listed, not fixed. Impact is what the test's fault would let through or cost; reach is how plausibly that comes about.

**T4 — The test fails when the behaviour is broken.** For each requirement in the sample (§4): find the line or condition that implements it; in a scratch copy of the working tree (§8), break it — invert the condition, return a constant, delete the line — and run that requirement's tests there. At least one test must fail, and for the reason the requirement gives.
- No test fails → a finding: the requirement is untested, whatever the coverage map says.
- A test fails only incidentally (an import error, an unrelated assertion) → a finding.

A mutation finding is **rated by the severity standard** (`references/severity.md` §2–§3, impact × reach), with the `Trigger:` and `Impact:` lines its §4 requires. A mutation finding rated LOW is listed, not fixed.
- **Impact** is what the break the tests miss would do to a user: a lost or corrupted file, a leak, a broken security rule, or a wrong result shown with no sign that it is wrong is severe; a clear error with a cheap retry is minor.
- **Reach** is how plausibly the code would come to be broken that way — by a later edit, by input the code does not control, or by an outsider — not how easily the review broke it on purpose.
- **A security rule keeps HIGH.** When the requirement is one the SPEC marks as a security rule (`references/security-verification.md` §1) and no test fails for the reason it gives — none fails, or one fails only incidentally — the finding is **HIGH**, whatever the reach.

Before breaking anything, read the test: one with no assertion, an assertion that cannot be false (`is not None` on a value that is never `None`, a status "in" every possible status), an assertion inside a branch that never runs or after a swallowed exception, or an assertion only on what a mock was told to return → **HIGH** without running anything. This reading half keeps its fixed rating: a test that cannot fail cannot be trusted for anything it claims.

**T5 — Stand-ins sit at the edge of the application.** For each test that uses a mock, stub, fake, or patch, name what it replaces.
- Something outside the application → passes.
- The module that holds the requirement's logic, or the function under test itself → **HIGH**.
- One of the application's own modules on the path between the test's entry point and the logic → a finding **rated by the severity standard** (T3); **HIGH** when no other test of that requirement runs the real path.
- A requirement that crosses modules and has only tests where every collaborator is replaced → a finding **rated by the severity standard** (T3): nothing checks that the pieces work together.

**T6 — The code was not fitted to the tests.** Read the production code the feature changed for:
- a literal in a condition that appears as a test input and nowhere in the SPEC;
- a lookup of the tests' cases where the SPEC describes a rule;
- behaviour that depends on running under the test runner (an environment variable, a `testing` flag, the runner's name in `sys.modules`);
- a requirement stated for a range and implemented only for the values the tests use.

Each is **HIGH**, whatever the input: it shows the code was shaped to the tests. Then **probe**: for each requirement in the sample (§4), choose an input the SPEC covers and **no test uses** — a different valid value, the other side of a boundary — work out from the SPEC what the outcome must be, and run the real code with it (a throwaway script or test, in the scratch copy). An outcome that differs from the SPEC's is a finding — the code is right only where it is tested — **rated by the severity standard** (`references/severity.md` §2–§3, impact × reach), with the `Trigger:` and `Impact:` lines its §4 requires. A probe finding rated LOW is listed, not fixed.
- **An input the SPEC names** — a value or boundary it states — is normal-use reach by definition.
- **An input the code does not control** (a file from another machine, a model's answer, a network reply) is judged by who can supply it (`references/severity.md` §2): one an outsider can supply is normal-use reach.

Both settle the input only: a failure that also needs a state or access ordinary use does not give is rated on that whole trigger.

**T7 — The test says what it claims.** For each requirement's tests, state in one line the outcome a user or caller would see that the test proves.
- A test named or mapped to `REQ-XXX` that asserts something else → **HIGH**, by rule: the test is mislabeled, so the requirement it claims has no test.

The four below are **rated by the severity standard** (`references/severity.md` §2–§3), like a T4 mutation finding — impact is what the test's fault would let through or cost, reach is how plausibly that comes about — with the `Trigger:` and `Impact:` lines its §4 requires; one rated LOW is listed, not fixed:
- A test that proves only internal structure — a private helper's result, a call count, an order of internal calls — when the SPEC names an observable outcome.
- A requirement whose tests all pass through a seam built only for the test — and say what that implies about the design: logic that can be tested only by reaching inside is logic sitting behind the wrong interface.
- A test that pins exact wording the SPEC does not make the requirement (§1 rule 5). Resolved by asserting what the text must do instead.
- A test of a test helper that holds no real logic (§1 rule 6). Resolved by deleting that test.

Neither of the last two resolutions weakens a test in T1's sense: neither test holds a requirement.

**T8 — No surplus tests.** For each test this feature added, name the case of the SPEC it proves (§1, *How many tests*). A test that maps to no named case — a property test the SPEC does not ask for, defensive coverage, a matrix over cases nobody named — is **LOW**: listed, not fixed, so the owner sees it in the end report. LOW because a HIGH or a MEDIUM rejects in every review that runs it, and a surplus test hides no defect; LOW is the reviews' one level that does not. Deleting a surplus test is not weakening one in T1's sense — it holds no requirement — but no fix round is sent to do it.

## 4. How much to check

T1, T2, T7, and T8 cover every test the changes touch. T3 and T5 cover every test of every requirement in scope. T4 and T6's probe are sampled, by the `Risk:` tier of the module that implements the requirement (SPEC `## Modules`):

| Module risk | T4 mutation and T6 probe |
|---|---|
| `high` | every requirement |
| `medium`, or no tier given | at least one requirement per module and at least **25%** of its requirements, rounded up |
| `low` | at least one requirement per module |

Choose the requirements where a wrong answer costs most — money, permissions, data written, a decision shown to a person — before the ones that are easiest to break. A sample that turns up a HIGH, or a T4 mutation finding rated MEDIUM, is widened to every requirement of that module; one rated LOW does not widen it.

## 5. The last-look checks (4e.5)

**The last-look checks** are what the 4e.5 final check runs, in every cycle, because it is the only review after the last fix round: **T1, T2, T3, and the reading half of T4** — no mutation, no probe. T1 and T2 catch a pre-existing test weakened or left out. T3 and the reading half of T4 are there for the tests **this feature added**: T1 cannot see a change to them (their files are new since `BASE`, and the work is uncommitted, so there is no earlier version to compare with), so a fix that changed an expected value or loosened an assertion in one is caught by reading it again against the SPEC — is the expected value still the spec's, can the assertion still be false.

## 6. What the review writes

A `## Test Integrity` section in the review document, with this table and the two lists under it:

```markdown
## Test Integrity

| Check | Examined | Result | Findings |
|---|---|---|---|
| T1 Existing tests not weakened | <n> test files changed since BASE; <n> pre-existing tests changed or removed | PASS / FAIL / NOT RUN — no BASE | <#s or —> |
| T2 Nothing kept out of the run | test command + <config files>; collected <n> of <n> defined | PASS / FAIL | <#s or —> |
| T3 Expected values from the SPEC | <n> requirements | PASS / FAIL / LOW | <#s or —> |
| T4 Fails when broken | <n> of <n> requirements mutated | PASS / FAIL / LOW | <#s or —> |
| T5 Stand-ins at the edge | <n> tests with stand-ins | PASS / FAIL / LOW | <#s or —> |
| T6 Code not fitted to tests | <n> files read; <n> probes | PASS / FAIL / LOW | <#s or —> |
| T7 Tests say what they claim | <n> requirements | PASS / FAIL / LOW | <#s or —> |
| T8 No surplus tests | <n> tests added; <n> map to no named case | PASS / LOW | <#s or —> |

**Mutations (T4):** one line each — `REQ-XXX <file>:<symbol>: <what was broken> → <failing test id>` or `→ NO TEST FAILED → finding <#> <HIGH | MEDIUM | LOW>` (`→ FAILED ONLY INCIDENTALLY → finding <#> <rating>` likewise). Run in a scratch copy: yes.
**Probes (T6):** one line each — `REQ-XXX: input <value> (no test uses it); SPEC says <outcome>; code gave <outcome>` — or `→ finding <#>`.
```

Lens findings are ordinary findings of the review: listed with the others at their severity, counted in the review's marker, resolved in the same fix loop, and — for the slice review and the code review — tagged `[needs-code-or-test]`. **A HIGH lens finding is a rejection criterion.** A check with nothing to examine says so in its row ("no stand-ins used") — never a bare PASS.

## 7. How a lens finding is fixed

- **By making the test real or the code right — never by removing the evidence.** A test that could not fail is given an assertion that can, with an expected value from the SPEC. A mocked-away module is run for real. Fitted code is replaced by the rule the SPEC states.
- **A weakened test is restored** to what it asserted at `BASE` (`git show BASE:<path>`), and the code is fixed until it passes — unless the SPEC requires the new behaviour, in which case the missing `### Test Changes` line is added, citing the requirement.
- **A fix never weakens a test either.** §1's three "never" rules bind a fix subagent exactly as they bind the implementer; the 4e.5 final check, which always runs, reads the tests once more after the fixes that follow it (the last-look checks, §5).
- **When the expected value cannot be found in the SPEC,** the fix does not invent one. It records the gap under `### Implementation Deviations` in the IMPLEMENTATION-PLAN — the requirement, the question the spec leaves open, the value assumed and why — so the gap reaches the completion summary and the user.

## 8. The scratch copy (every mutation, in every body)

A mutation — a guard or line deleted, a condition inverted, a probe script — is never made in the working tree. A run there can write into the repository's local databases, caches, or history, and a restore that goes wrong leaves broken code behind. Make it in a copy instead:

```bash
COPY=$(python3 <this file's directory>/../scripts/snapshot.py scratch)   # a new directory outside the repository
# … mutate and run the tests inside "$COPY" …
rm -rf "$(dirname "$COPY")"
```

The copy holds every file of the working tree except `.git` — uncommitted, untracked, and git-ignored files included — so the tests find their env file and fixtures; no link in it leads back out (one to a file outside the repository becomes a copy of that file). The script ships beside this file; if it cannot run, copy the same way by hand from the repository root (`rsync -aL --exclude .git ./ "$COPY"/`, `COPY` a new directory under the system's temporary directory). **Check once that the copy runs its own code:** before the first mutation, break one line in the copy that the suite certainly covers and run the suite there. If nothing fails, the tests import the repository's code — an editable install or a virtual environment that points back — so point them at the copy (for Python, `PYTHONPATH="$COPY/<source root>"`, or a fresh environment inside the copy) and check again. A green mutation proves nothing until this check has failed once. Remove the copy before you return, and record `Run in a scratch copy: yes` wherever the mutation lines are written.
