# Early trial — when the brief names one

Before slice 1, on a clean tree, in a fresh session or the approval's. It tries the brief's assumption cheaply and for real; it builds no part of the feature.

## Run it

1. Folder: `RECORDS/trial/<n>/`, a new one per attempt. Write only there. The script may import the application's code and runs from the repository root. Record `Next: trial <n>`.
2. Real model, service or library, on invented or public input or what the brief names; never a real user's text of your choosing. Use the credentials the application uses; never print, copy or store one. Nothing the brief does not name that others would see or that cannot be undone.
3. **The script counts its calls** and cannot pass the brief's limit. Before each call it writes `results/call-<k>.started`; after it, the answer only, with credentials and private details as `[redacted]`; at the end `results/COMPLETE`. A started call has been made: it is never made again, also after an interruption. With `COMPLETE` there, make no call.
4. Judge every result by the brief's passing line alone. Never loosen it, never repeat a call because its answer was bad. Too few results to decide, no network, no credential, a step only a person can do: *could not be run*, and the script is left as one complete command. Find out why a failed one failed from the results you have.
5. Write `RESULT.md` beside it: passed, failed or not run; n of m and what was wrong; what worked (prompt wording, options) for slice 1; the smallest change the results point to.

**Passed:** `Trial: passed` and one result line under `## Early trial` in the brief; commit it alone (`trial`, `Verified: none`); go on to slice 1, which starts from what worked.

## S2 — it did not pass, or could not be run

> The trial [did not pass | could not be run]. Nothing is built. Tried … passing meant … got … Suggested: … Reply `retry <change>`, `change the brief: …`, `go on`, or `stop`; [could not be run: run this, then `done`: …].

- `retry <change>`: a new attempt with that change and no other, at most the brief's calls again.
- `change the brief: …`: a new revision and S1.
- `go on`: `Trial: accepted by you, [date]`, one line in the brief, committed as above; slice 1.
- `done`: judge what the owner's run left; make no call and change nothing in `results/`.
- `stop`: as `SKILL.md` says.
