# sdd-core — the middle build path at a glance

A picture of what `/sdd-core` does, step by step, as of agent-engineering 5.21.0. It is a reading aid for people: the skill itself runs from `skills/sdd-core/SKILL.md` and the files it names (`steps/`, `references/review.md`, `when/`), and those are the source of truth when this page and they disagree.

**How to read it.** Rounded boxes are work done in the main conversation — `sdd-core` spawns no subagents. Red boxes are places it **waits for you**: the six stops are numbered S1 to S6; the interview also waits, but is not one of the six. Grey boxes are Codex reviews and the hand-off to another path. Green boxes are local commits; nothing is ever pushed.

## Which path: sdd-lite, sdd-core or sdd-flow

```mermaid
flowchart TD
    task(["A feature or change"]) --> q1{"Does it need any<br/>decisions from you?"}
    q1 -- "no: a one-line fix" --> plain["Just make it<br/>no brief, no records"]:::other
    q1 -- "yes" --> q2{"Small and clear,<br/>in one part?"}
    q2 -- "yes" --> lite["/sdd-lite<br/>one page, one review"]:::other
    q2 -- "no" --> q3{"Several slices, delivery tiers,<br/>checked model answers,<br/>or security rules?"}
    q3 -- "yes" --> core("/sdd-core")
    q3 -- "you want the full lifecycle:<br/>research, spec, specialist panel" --> flow["/sdd-flow"]:::other

    classDef other fill:#eeeeee,stroke:#888888,color:#000
```

`sdd-core` exists because, on one video app, `sdd-flow` used about twenty times the output tokens of plain Claude Code for the same final acceptance results, while its reviews and its early trial each caught a real fault. It keeps those — one approved brief, the trial, independent reviews — and drops the research document, spec, plan, panel and subagents. It has not been compared with plain Claude Code (`proposals/sdd-core-2026-11-28.md`, sections 1 and 9). A build does not switch paths midway; a later tier may use another one.

## The whole run

```mermaid
flowchart TD
    start(["/sdd-core task"]) --> ground("1 — Ground and interview<br/>code, glossary, ADRs, tier plan, tracing record<br/>bug fix: look up its class in the defect ledger<br/>next tier: copy the feedback left on its BB task")
    ground --> ask["You answer the questions<br/>one message, a recommended answer for each"]:::stop
    ground -- "nothing open" --> brief
    ask --> brief("2 — Brief, about two pages<br/>part 1 for you: decisions, left out,<br/>beyond the request, growth budget<br/>part 2 for the builder: cases, failure cases,<br/>security rules, files, slices")
    brief -- "risky work" --> rb["Codex reviews the brief, once"]:::other
    rb --> s1
    brief -- "ordinary work" --> s1["S1 — you approve the brief<br/>changes beyond the request stay off:<br/>opt in B1 to turn one on<br/>optional reminders: /worth-building,<br/>/simplicity-challenge, /show-me,<br/>/ai-agent-security-review, /observability-init"]:::stop
    s1 -- "answers or changes,<br/>or tracing appeared or went:<br/>new revision" --> brief
    s1 -- "approve" --> c1["Commit: approved"]:::commit
    c1 -- "a round was open<br/>(after a cut)" --> back("back to that round,<br/>from the same base")
    c1 -- "a trial is named" --> trial("4 — Early trial<br/>a throwaway script, real and bounded")
    c1 -- "no trial" --> slice
    trial -- "passed" --> ct["Commit: trial"]:::commit
    ct --> slice
    trial -- "failed, or could not run" --> s2["S2 — retry, change the brief,<br/>go on, or stop"]:::stop
    s2 -- "retry, or done:<br/>you ran it yourself" --> trial
    s2 -- "change the brief" --> brief
    s2 -- "go on" --> ct

    slice("5 to 7 — One slice<br/>its own fresh session: build, review, gate<br/>drawn below") --> c2["Commit: slice n"]:::commit
    c2 --> s3["S3 — the pause<br/>what was built, how to try it,<br/>what the review found"]:::stop
    s3 -- "a change within the brief:<br/>a new slice" --> slice
    s3 -- "a change beyond it" --> brief
    s3 -- "continue, slices left" --> slice
    s3 -- "continue, none left:<br/>two or more slices,<br/>or risky work" --> er["8 — End review, fresh session<br/>Codex reads the brief and the whole diff"]:::other
    s3 -- "continue: one slice<br/>of ordinary work" --> close
    er --> ef("Fix, one check by Codex<br/>a HIGH still open: S4")
    ef --> close("9 — Close-out gate<br/>code changed since the last slice:<br/>Try it, S4, growth and S5 again<br/>whole suite and checks green")
    close -- "judged evals" --> s6["S6 — you accept the<br/>model's scored answers"]:::stop
    close -- "no judged evals" --> last
    s6 -- "a wrong answer: one fix,<br/>one new eval run, one check" --> close
    s6 -- "accept" --> last("Records that last<br/>ADRs listed in the brief, glossary,<br/>tier plan, user docs, defect ledger")
    last --> c3["Commit: close-out"]:::commit
    c3 --> rep("Tier: BB task done<br/>process records deleted, last reviews kept<br/>Report, optional reminders: /retro,<br/>/eval-harvest, /observability-init")

    classDef stop fill:#fde2e2,stroke:#c0392b,color:#000
    classDef other fill:#eeeeee,stroke:#888888,color:#000
    classDef commit fill:#e2f4e2,stroke:#2e8b57,color:#000
```

You can also reply `stop` at any stop: code and records stay as they are, and `/sdd-core continue ###` takes the build up again at that stop.

## Inside one slice

```mermaid
flowchart TD
    b("Build case by case<br/>extend before adding; a real test per named case<br/>risky: prove each security rule in a scratch copy<br/>evals on: write the cases before changing a prompt") --> g("Whole suite and checks pass<br/>eval run and trace run, if this slice touches them")
    g --> r["Codex reviews the slice<br/>each finding HIGH, MEDIUM or LOW"]:::other
    r -- "failed twice:<br/>not reviewed" --> s4
    r -- "nothing to fix" --> t
    r -- "HIGH or MEDIUM" --> f("Fix with a test that fails without it<br/>fit findings: remove or merge code<br/>LOW: listed, not fixed")
    f --> c["One check of the fixes, by Codex<br/>an open MEDIUM is listed"]:::other
    c --> t{"Try it: does it show<br/>what the brief says?"}
    t -- "no: one fix,<br/>one check" --> t
    t -- "still not" --> s4
    t -- "yes" --> h{"Any HIGH<br/>still open?"}
    h -- "yes" --> s4["S4 — fix, accept, cut a case, or stop<br/>not reviewed: retry in place of fix<br/>not finished: no accept"]:::stop
    s4 -- "fix: one more fix and check<br/>retry: that one thing again" --> t
    s4 -- "accept: listed in the brief" --> w
    s4 -- "cut" --> cut["S1 — you approve the smaller brief<br/>it is committed alone, the cut code removed"]:::stop
    cut --> t
    h -- "no" --> w{"Growth over<br/>1.5 times the budget?"}
    w -- "yes" --> s5["S5 — new budget,<br/>cut, or stop"]:::stop
    s5 -- "new budget" --> gr
    s5 -- "cut" --> cut
    w -- "no" --> gr{"Whole suite and<br/>checks green?"}
    gr -- "no, after one attempt<br/>to fix: not finished" --> s4
    gr -- "fixed: a code edit goes<br/>back to Try it" --> t
    gr -- "yes" --> l("Findings to the defect ledger<br/>your decisions to the brief")
    l --> done["Commit: slice n<br/>then S3, the pause"]:::commit

    classDef stop fill:#fde2e2,stroke:#c0392b,color:#000
    classDef other fill:#eeeeee,stroke:#888888,color:#000
    classDef commit fill:#e2f4e2,stroke:#2e8b57,color:#000
```

## The six stops

| Stop | When | You reply |
|---|---|---|
| S1 Brief approval | The brief is ready, or was revised. Refused while a question is open or files must be moved first | `approve` (a risky brief Codex did not review: `approve unreviewed`), answers, `opt in B1`, or changes |
| S2 Failed trial | The trial did not pass or could not be run; nothing is built | `retry <change>`, `change the brief: …`, `go on`, `stop`; `done` after running it yourself |
| S3 Slice pause | A slice is committed | What to change, or `/sdd-core continue ###` in a fresh session |
| S4 Unresolved problem | A HIGH still open after the one check, a review that failed twice, or work that is not green | `fix` (recommended), `accept`, `cut <case>`, `stop`; `retry` for a failed review, eval run or set-up. Not finished: no `accept` |
| S5 Growth overrun | Source or test lines over 1.5 times the budget | `budget <source> <tests>`, `cut <what>`, `stop` |
| S6 Eval sign-off | Before close-out, only with judged evals | `accept`, or what is wrong; model unreachable twice: `retry` or `accept unmeasured` |

Approving the brief also approves local commits and the decision records it lists. A choice the brief leaves open is never a question mid-build: it takes the option that keeps today's behaviour, or the smallest one that fails loudly, and the pause lists it.

## Picking the work up again

```mermaid
flowchart TD
    cont(["/sdd-core continue"]) --> find{"Which build?"}
    find -- "no number,<br/>two open builds" --> which["Refused: name one"]:::other
    find -- "the number given,<br/>or the only open one" --> rev{"A Codex run left<br/>unfinished?"}
    rev -- "it ended: finish recording it;<br/>no result: put the files back, run it again" --> git
    rev -- "no" --> git("Compare progress.md with git<br/>git wins: a committed slice is done")
    git -- "changes the records<br/>do not explain" --> show["Shown to you,<br/>never discarded"]:::stop
    git --> wait{"Waiting for you?"}
    wait -- "S3 already shown" --> next("Your continue is the answer<br/>go on")
    wait -- "another stop, a pause saved by<br/>checkpoint, or the interview" --> again["Shown again"]:::stop
    wait -- "no" --> next2("Go on at Next")

    classDef stop fill:#fde2e2,stroke:#c0392b,color:#000
    classDef other fill:#eeeeee,stroke:#888888,color:#000
```

- **`checkpoint`**, said at any time, brings `progress.md` up to date so you can clear the session. It commits nothing and answers nothing. `/adhoc-compact` does the same when the session worked on the one open build and nothing else is pending; otherwise it asks.
- **A lost worktree** costs the open slice: the approved brief and every committed slice are in git, and the slice's reviews and proofs are made again.

## What it leaves behind

| Kept in git | Kept only in this checkout | Not written |
|---|---|---|
| The brief (`SDD/briefs/`) | While the build is open: `SDD/.records/core/###-name/` — `progress.md`, reviews, proofs, results | Research document |
| ADRs (`SDD/adr/`) and glossary terms | After close-out: the latest review of each slice and of the whole, until the next `sdd-core` build starts | Spec, implementation plan, slice files |
| Tier plan, when the feature has one | | Specialist panel and its findings |
| Defect ledger: `SDD/defects.jsonl`, `SDD/defects-setup.json` | | Run logs, kept after close-out |
