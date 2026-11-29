# Implementation Progress Compaction

Interactive entry point for compacting an active **implementation** phase. The full instruction set lives in this plugin's `sdd-flow` skill and is shared with the orchestrated flow — this command runs it in your own session instead of a spawned subagent.

## 0. Open sdd-core build

**First, before reading or writing anything else, look for an open `sdd-core` build:** a `SDD/briefs/BRIEF-*.md` with `Flow: sdd-core` that is `draft`, `approved`, or `shipped`, whose `SDD/.records/core/[###]-[name]/progress.md` is in this checkout and holds no `Stopped:` line. None → everything below works as it always has. With one, go on only when an unfinished `sdd-flow` cycle is in its **implementation** phase, **and** this session worked on that cycle and holds none of the open build's changes. Otherwise write nothing, say that this command belongs to `sdd-flow`, and point to `/adhoc-compact`, which saves the build.

## 1. Resolve the body path

Resolve `SKILL_ROOT` = this plugin's `skills/sdd-flow` directory, in this order:

1. `${CLAUDE_PLUGIN_ROOT}/skills/sdd-flow`
2. **Plugin cache:** `~/.claude/plugins/cache/pablooliva/agent-engineering/<latest-version>/skills/sdd-flow` (highest version dir)
3. **Dev/repo checkout:** the `agent-engineering/skills/sdd-flow` directory of the working repo

The body is `SKILL_ROOT/bodies/implementation-compact.md`. If it cannot be found, say so and fall back to `/adhoc-compact` rather than improvising a template.

## 2. Read the body and adapt its framing

Read the body in full, then follow it — **with these substitutions**, because you are the main conversation, not a spawned subagent:

- **Ignore the spawned-subagent preamble.** There is no orchestrator, no prompt-supplied artifact paths (resolve them yourself: from `SDD/.records/progress.md`'s record of the feature in progress first, and by looking in `SDD/` only when it names none), no Reads-counter safety-net, and no flat-orchestration ban — you may use whatever tools the task needs.
- **Ignore the ≤100-word return contract** and the closing "the orchestrator will spawn a continuation agent" line. Report to the user instead (step 4 below).
- **Keep everything else verbatim**: the compaction file path and naming (`SDD/.records/compacted/implementation-compacted-[YYYY-MM-DD_HH-MM-SS].md`), the document template, and the `progress.md` append rules — including the `## PARTIAL: needs continuation` block that records the compaction file's full path. `/agent-engineering:continue` finds the file from that block.
- **A pending halt stays latest.** If the latest block in `progress.md` is an `## Awaiting …` block, an `sdd-flow` run is stopped waiting for an answer, and the flow finds that stop by its being the latest block. Write your progress entry and the `## PARTIAL` block directly **above** it, never below it.
- **Do not commit.** The body's "Leave the Working Tree Uncommitted" section applies here as written whenever an `sdd-flow` run is implementing this feature (`progress.md` has `## Feature - Implementing` with no later `## Implementation - Committed`): the flow makes one commit per slice or feature, after its review, and a commit made here would put unreviewed code into history ahead of that. Outside a flow, committing before clearing the session is the user's call — mention `/commit`, and never commit unasked.

## 3. Rotate `progress.md` if oversized

Apply the same ~500-line rotation as `/adhoc-compact` step 4: archive completed-feature history and resolved blocks to `SDD/.records/progress-archive/`, keep a bounded `## Current State` carrying canonical phase-state lines verbatim, and carry any pending `## Awaiting *` / `## PARTIAL*` blocks (prefix match) forward verbatim as the latest blocks. Everything kept in the live file stays byte-identical.

## 4. Hand back to the user

Report the compaction file path and where implementation stopped, then tell the user to `/clear` (or start a fresh session) and run `/agent-engineering:continue` (with the prefix — the `sdd` plugin ships an older `/continue`), which loads the file named in that `## PARTIAL: needs continuation` block and resumes from its `## Continuation Priorities`.
