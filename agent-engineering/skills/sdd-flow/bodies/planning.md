# Initialize Planning/Specification Phase

You are a spawned subagent in an orchestrated /sdd-flow run. Your prompt provides resolved artifact paths and identifiers — use them verbatim. This file is your complete instruction set. Do not spawn subagents or invoke slash commands/skills, even if an Agent/Task tool is available — the flow’s flat-orchestration contract forbids it; all work happens inline in your own context.

SPECIFICATION PHASE INITIALIZATION

Starting planning phase based on completed research.

## Initial Context Load

1. **Read Progress File:**
   - Load `SDD/.records/progress.md` to understand research completion status
   - The research document is the path in your prompt — do not take it from this file, which may also reference earlier features' research
   - Note any important context from the research phase

2. **Read Ubiquitous Language Glossary:**
   - If `SDD/UBIQUITOUS_LANGUAGE.md` exists, load it. This is the project-wide glossary of domain terms — use these names exactly when writing the spec, in preference to any synonyms or near-synonyms. Aligning vocabulary with the glossary is non-negotiable; if the spec needs a term not in the glossary, propose it as an addition (captured during the planning-complete phase's glossary-delta step).
   - If the glossary does not exist, proceed without it.

3. **Read the Design Brief:**
   - Read the design brief at the path in your prompt (`SDD/requirements/DESIGN-[###]-[feature-name].md`). Your prompt states its approved revision and tier. The user read and approved this document; the spec you write is held to it.
   - On a re-plan your prompt also names the slice review or the early trial's `TRIAL.md` behind it. Read it as evidence for what the revised brief decided; it adds no scope of its own.

4. **Read the Tier Standard and Tier Plan (tiered features only):**
   - When your prompt gives an approved tier of `1`, `2`, or `3`, read **TIERS** (the tier standard — tiers, the floor, the cut tests) and **TIER_PLAN** (what this feature's tiers contain, with its Deferred table) at the paths in your prompt.
   - When the approved tier is `none`, the feature is untiered: skip this, omit `tier:` from the frontmatter, and omit `## Deferred to Later Tiers`.
   - Tiered or not, read TIERS → *Beyond the request* (Planning Process, step 2).

5. **Read the Tracing Inputs:**
   - Your prompt carries the line `Observability record: present` or `Observability record: absent` — whether this application has the tracing foundation. A prompt with no such line (a flow that began before tracing was part of the flow) is read as `absent`.
   - When it is `present`, your prompt also gives the path of the tracing standard (**TRACING**). Read its sections *What gets a span — the three traced kinds* and *Adding code to a traced application*: they define the three kinds of call you will mark in the planned call graph (Planning Process → *Planned call graph rules*).
   - When it is `present`, your prompt also gives the path of the evals reference (**EVALS**). Read it only when evals are on for this spec (the table under `evals:`, Specification Frontmatter Fields) — then its §1, §2, and §6: the two kinds of eval, how a case is written, and what binds a case once it is written (Planning Process → *Eval rules*). When your prompt has a `HARVEST:` line, read §2's *A case harvested from a real trace* whether evals are on or off (*Eval rules* → Harvested cases).

6. **Read the State Model Reference:**
   - Read **STATE_MODEL** at the path in your prompt, §1 and §3. When the design brief draws a state model at the end of its `## How it will work`, the spec maps it (Planning Process, steps 7 and 8). When the brief says `State model: not applicable`, write no `### State model` — unless the requirements plainly move a thing through named states, in which case draw it by §2 and record it under `## Deviations from Design Brief` (§3).

6.5. **Read the Hostile-Input Rules:**
   - Read **HOSTILE_INPUT** at the path in your prompt, §1 and §2. The design brief's `Inputs it does not control:` line (in its `## How it will work`) names the inputs the change reads; the spec writes their cases (Planning Process, step 7, *Input boundaries*). A brief whose line says `none`, or that has no such line, gets no `### Input Boundaries` section. If your prompt has no `HOSTILE_INPUT` path, return a failure to the orchestrator naming it.

7. **Update Progress for Planning Phase:**
   - Add a new planning section to `SDD/.records/progress.md`
   - IMPORTANT: Preserve all research phase information - do NOT delete or reset it
   - Add reference to the SPEC document being created
   - Document the transition from research to planning phase

## Specification Setup

1. Create `SDD/requirements/SPEC-[###]-[feature-name].md` document where:
   - `[###]` matches the research document number (e.g., if using RESEARCH-042, create SPEC-042)
   - `[feature-name]` is a kebab-case description matching the research document (e.g., "user-authentication", "csv-export")
   - Full example: `SPEC-042-user-authentication.md`

## Prerequisite Verification

Before creating specification:

1. **Use the Research Document Named in Your Prompt:**
   - The research document is the `SDD/research/RESEARCH-[###]-[feature-name].md` path in your prompt. Do not list `SDD/research/` to find or choose one — other research documents there belong to earlier features and tiers.
   - If the path is missing from your prompt, or the file is missing or unreadable, return a failure to the orchestrator naming it; write no stop note.
   - Verify the research document is complete (has all sections filled)

2. **Confirm Research Completeness:**
   - System Data Flow: Documented with specific file:line references
   - Stakeholder Mental Models: All perspectives captured
   - Production Edge Cases: Historical issues analyzed
   - Files That Matter: Core logic and tests identified
   - Security Considerations: Auth/privacy/validation documented
   - Testing Strategy: Test scenarios outlined
   - Documentation Needs: Section identifying future docs requirements is complete

3. **Validate Research Quality:**
   - If any research sections are missing or incomplete, note this in the progress file
   - Check if the research-complete step was run (look for completion marker in progress.md)
   - If research is not complete, return a failure to the orchestrator naming the missing or incomplete sections. Write no spec and no stop note.

## Specification Document Structure

Create the specification using this enhanced template:

```markdown
---
review_panel: [module-depth, security]
cross_cutting_decisions: []
delivery_mode: per-slice
agent_security: auto
tracing: auto
evals: auto
tier: 1
---

# SPEC-[###]-[feature-name]

## Executive Summary

- **Based on Research:** RESEARCH-[###]-[feature-name].md
- **Based on Design:** DESIGN-[###]-[feature-name].md (revision N, Tier T)
- **Creation Date:** [YYYY-MM-DD]
- **Author:** Claude (with [user's name if known])
- **Status:** Draft/In Review/Approved

## Research Foundation

### Production Issues Addressed
- Issue #[XXX]: [Brief description from research]
- Issue #[YYY]: [Brief description from research]

### Stakeholder Validation
- Product Team: [Key requirements from research]
- Engineering Team: [Technical constraints from research]
- Support Team: [Common pain points from research]

### System Integration Points
- [List key integration points identified in research with file:line references]

## Intent

### Problem Statement
[Clear statement of the problem being solved, based on research findings]

### Solution Approach
[High-level approach to solving the problem]

### Expected Outcomes
[What will be different after implementation]

## Deviations from Design Brief

[`None.` — or one entry per departure:]

- **[decision | scope | footprint | slice-outline]:** the brief said [X]; this spec says [Y]. **Why:** [research finding, arithmetic, or review finding that required it].

## Deferred to Later Tiers

> **Tiered specs only** (`tier:` present). Omit this section entirely when the spec has no `tier:`.
>
> What this tier deliberately leaves out. Reviewers treat every row as left out on purpose. Deferred items carry **no** `REQ-` / `EDGE-` / `FAIL-` ID — they are not requirements of this tier — so every "each REQ / each EDGE" rule in the flow covers this tier's items and nothing else. Write `None.` when nothing is deferred (always the case for `tier: 3`).

| ID | Item | To tier | Why it was safe to leave out | If reached now | Cost to add later | Came from |
|---|---|---|---|---|---|---|
| DEFER-001 | [behaviour left out — never a module or interface] | 2 | [reason, naming the cut test] | [FAIL-XXX — the loud failure this tier implements — or "not reachable"] | cheap / moderate / expensive | [proposal / review / implementation] |

## Success Criteria

### Functional Requirements
- REQ-001: [Specific, testable requirement]
- REQ-002: [Another specific requirement]
- REQ-003: [Whenever a requirement targets or constrains a quantity, state the number and its unit. "Improves relevance", "shifts appropriately", "significantly reduces" are not requirements — they are placeholders for a number nobody wrote down.]

### Non-Functional Requirements
- PERF-001: [Performance requirement with specific metrics]
- SEC-001: [Security requirement from research — if it caps, bounds, or budgets a quantity, state the bound and its unit]
- UX-001: [User experience requirement]

### Quantitative Ledger

> Every number this spec asserts, in one table — the goals it must hit and the bounds it must respect, side by side. Downstream reviewers do arithmetic against this table; they do not go hunting for numbers scattered across the document.
>
> If the spec asserts no quantities at all, replace the table with the single line `No quantitative goals or constraints.` and move on. Do not fabricate numbers to fill it.

| ID | Kind | Quantity (with unit) | Value or bound | Bears on |
|---|---|---|---|---|
| [REQ-XXX] | goal | [what is being moved or reached, with unit] | [target value, threshold to cross, or required delta] | [IDs of constraints that limit this] |
| [SEC-XXX / PERF-XXX] | constraint | [the same or an overlapping quantity, with unit] | [cap, bound, budget, or ceiling] | [IDs of goals this limits] |

> **Kind** is `goal` (a value to reach, a threshold to cross, a delta to produce) or `constraint` (a cap, bound, limit, budget, rate/size/latency ceiling). **Bears on** is the cross-reference that makes the arithmetic checkable: for each goal, list every constraint acting on the same quantity or on the mechanism that moves it; leave `—` only when genuinely none does.

## Edge Cases (Research-Backed)

### Known Production Scenarios
- EDGE-001: **[Scenario name]**
  - Research reference: [Section from RESEARCH-XXX]
  - Current behavior: [What happens now]
  - Desired behavior: [What should happen]
  - Test approach: [How to verify]

- EDGE-002: **[Another scenario]**
  - Research reference: [Section from RESEARCH-XXX]
  - Current behavior: [What happens now]
  - Desired behavior: [What should happen]
  - Test approach: [How to verify]

### Input Boundaries
> Only when the brief's `Inputs it does not control:` line names an input (Planning Process, step 7, *Input boundaries*). One entry per case an input can really meet; each states the outcome the code gives.

- EDGE-XXX: **[input] — [the hostile case, e.g. the file is a symlink]**
  - Rule: HOSTILE_INPUT §2.[n] (in place of a research reference)
  - Desired behavior: [the outcome — the refusal and its message without the value, a default, an error and its exit]
  - Test approach: [the real input that drives it — a real symlink, a git command that really fails]

## Failure Scenarios

### Graceful Degradation
- FAIL-001: **[Failure type]**
  - Trigger condition: [What causes this failure]
  - Expected behavior: [How system should handle it]
  - User communication: [Error messages/feedback]
  - Recovery approach: [How to recover]

- FAIL-002: **[Another failure type]**
  - Trigger condition: [What causes this failure]
  - Expected behavior: [How system should handle it]
  - User communication: [Error messages/feedback]
  - Recovery approach: [How to recover]

## Implementation Constraints

### Context Requirements
- **Context discipline:** implementation subagents operate under the sdd-flow Safety-Net (their context is measured by the plugin's hook; no self-checks)
- **Essential files for implementation:**
  - [file path]:lines [why needed]
  - [file path]:lines [why needed]
- **Files requiring multi-pass inline analysis:**
  - [file path] - [why it may need multiple passes or careful inline review]

### Technical Constraints
- [Constraints from research - framework limitations, API restrictions, etc.]
- [Performance requirements from stakeholders]
- [Security requirements from research]

## Modules

For each module created or significantly changed by this feature, articulate the public interface and the complexity it hides. Prefer **deep modules**: a lot of behaviour behind an interface that is small for callers to learn. Depth is **leverage** — behaviour a caller gets per fact of interface it must know — not a ratio of interface size to implementation size. Reject shallow modules — ones a caller must learn nearly as much to use as to do the work itself — as a default position; if a module must be shallow, justify it explicitly.

Each module also carries a **Risk** tier consumed by code review to scale review depth proportionally.

### MODULE-001: [name]
- **Public Interface:** [everything a caller must know to use the module correctly: exported functions, types, endpoints, or commands (signatures, not implementation hints), plus any invariants the caller must uphold, required call order, error modes it must handle, configuration it must supply, and performance bounds it must respect. Keep it small to learn.]
- **Hides:** [the behaviour callers are spared — algorithms, state machines, external integrations, error recovery, caching, etc. Apply the deletion test: if deleting this module would leave callers making the same call one level down, with nothing more to own, the module is shallow; restructure or justify.]
- **Risk:** [low | medium | high]
  - **low** — boundary-only consequences; failure is recoverable and contained. Reviewer attention focuses on interface contract and tests at the boundary.
  - **medium** — default. Standard review depth.
  - **high** — failure has outsized consequences (financial, security, data integrity, irreversible side effects, regulatory exposure). Reviewer attention extends to internals.
- **Spec refs:** [REQ-XXX, EDGE-XXX, FAIL-XXX implemented by this module]
- **Justification (if shallow):** [Only required if a caller must learn about as much to use the module as to do the work itself. Explain why depth was sacrificed — e.g., framework requires this shape, integration adapter with no logic to add, etc. A later tier's needs are never a justification.]

### MODULE-002: [name]
[Same structure.]

[Add as many modules as the feature touches. If the feature does not introduce or significantly change any module — e.g., a config-only change — write a single line stating that and skip module entries.]

### Planned call graph

> **Only when tracing is on for this spec** (`tracing:` under Specification Frontmatter Fields). Otherwise omit this sub-section entirely.

One tree per entry point this feature adds or changes. Mark every node of a traced kind; only marked nodes are compared with a trace.

~~~text
handle_upload(req)                              [entry: POST /uploads]
├─ validate(req) -> UploadSpec
├─ store_blob(spec) -> BlobRef                  [external: object store, host from BLOB_ENDPOINT]
├─ extract(blob) -> Document                    [LLM, max 1 call]
└─ index(document) -> None                      [external: qdrant — not exercised in tests: no test instance]
~~~

### State model

> **Only when the design brief draws one** — then copy it unchanged — **or when the brief says `not applicable` and the requirements plainly move a thing through named states** — then draw it by STATE_MODEL §2 and record that as a deviation (§3). Otherwise omit this sub-section entirely.

[The brief's line naming the thing and where its state is held, its Mermaid diagram, and its **Never:** list — copied unchanged.]

| Move | Kind | Required by |
|------|------|-------------|
| [from] → [to]: [event] | allowed | REQ-XXX |
| [from] → [to] | forbidden | EDGE-XXX — [what the refusal does] |

## Delivery Slices

> **Required only when `delivery_mode: per-slice`.** Omit this section entirely when `delivery_mode: whole-feature` (the default).
>
> A slice is a **concentrated function with a thread line through every relevant layer** this feature touches. It is testable in a focused way; exercising it surfaces the interaction and behavior of every layer it crosses.
>
> Slices are **not restricted to user-facing behavior**. A slice could be an internal pipeline trigger, a webhook handler, a batch job's primary path, or a user-facing form submission. The defining property is the **vertical thread**, not the audience.
>
> SLICE-001 must be the thinnest possible end-to-end happy path — its only job is to prove the thread exists. Subsequent slices add capability and harden edges.
>
> Slice IDs are `SLICE-` plus three digits. When a re-plan splits an existing slice, its parts may keep the number and take one lowercase letter (`SLICE-005a`, `SLICE-005b`) instead of renumbering the slices after it. No other suffix is valid (`^SLICE-\d{3}[a-z]?$`).

### SLICE-001: [name]
- **Concentrated function:** [one-line description of the vertical thread this slice delivers]
- **REQs satisfied:** [REQ-XXX references — full or partial. A slice may partially satisfy a REQ; later slices fill it in. Mark partial coverage explicitly, e.g., "REQ-003 (partial: happy path only)".]
- **Modules touched:** [MODULE-XXX entries this slice cuts through. Use the `Spec refs:` field on each module as the raw material for this list.]
- **Traced nodes:** [Only when tracing is on; omit the line otherwise. The marked nodes of `### Planned call graph` that this slice brings into existence, each with its kind — e.g. `handle_upload [entry], store_blob [external]` — or `none`.]
- **State moves:** [Only when the spec has `### State model`; omit the line otherwise. The moves of its table, allowed and forbidden, that this slice brings into existence (STATE_MODEL §3) — e.g. `pending → analyzed, analyzed → pending (forbidden)` — or `none`.]
- **Evals:** [Only when evals are on; omit the line otherwise. The cases of `### Evals` this slice is the first to be able to pass — e.g. `EVAL-001, EVAL-003 (case 1)` — or `none`.]
- **Acceptance check:** [a single, focused test that proves the slice works end-to-end. Ideally an automated test name; manual verification step otherwise.]
- **Try it:** [for the person who approved the brief, who does not read code: each step as a complete command run from the repository root — one per line, nothing left to fill in, output under `$TMPDIR` — then what they should see, in plain words, no test names. Mark a step that makes a real model or paid call, or that needs a person (watching, logging in), `(owner runs)`. When nothing can be seen by hand yet, say so and why, in one line.]
- **Sequence rationale:** [why this slice is at this position. SLICE-001 = thinnest end-to-end happy path; subsequent slices add depth, edge cases, and additional concentrated functions.]

### SLICE-002: [name]
[Same structure.]

[Add as many slices as the feature decomposes into, ordered by delivery sequence.]

## Validation Strategy

### Automated Testing
- Unit Tests:
  - [ ] [Specific test scenario from research]
  - [ ] [Another test scenario]
- Integration Tests:
  - [ ] [Integration point test]
  - [ ] [Another integration test]
- Edge Case Tests:
  - [ ] Test for EDGE-001
  - [ ] Test for EDGE-002

### Evals

> **Only when evals are on for this spec** (`evals:` under Specification Frontmatter Fields). Otherwise omit this sub-section entirely.

| ID | Requirement | Behaviour checked | Kind | How the requirement is met |
|---|---|---|---|---|
| EVAL-001 | REQ-004 | Every required field of the extraction is present | hard | by this eval: it blocks |
| EVAL-002 | REQ-005 | The summary names the source's figure and no other | hard | by this eval, for the figure; the rest by sign-off |
| EVAL-003 | REQ-005 | The summary is faithful to the source | judged | by sign-off (Manual Verification) — the score informs it |

#### EVAL-001 cases
1. **Input** — [each part of the input by name, written out in full: an invented example, never a real user's text]
   **Must contain:** [phrase, field, or pattern] · **Must not contain:** [phrase or pattern]
2. **Input** — [an input the feature must refuse]
   **Must contain:** [the refusal, as the application words it]

#### EVAL-003 cases
1. **Input** — [written out in full]
   **Rubric:** 5 — [what the best output looks like]. 3 — [a middling one]. 1 — [the worst].

### Manual Verification
- [ ] [User flow to verify]
- [ ] [Admin functionality to check]
- [ ] [Error handling to validate]
- [ ] **Sign-off: REQ-005** — accepted by the user at the final commit checkpoint, on the scores and outputs of EVAL-003. [Only when evals are on: one line per sign-off requirement, in exactly this form. Otherwise no such line.]

### Performance Validation
- [ ] [Metric to measure with target value]
- [ ] [Another metric with benchmark]

### Stakeholder Sign-off
- [ ] Product Team review
- [ ] Engineering Team review
- [ ] Security Team review (if applicable)
- [ ] Legal/Compliance review (if applicable)

## Dependencies and Risks

### External Dependencies
- [API/Service dependencies from research]
- [Third-party library dependencies]

### Identified Risks
- RISK-001: [Risk description and mitigation plan]
- RISK-002: [Another risk and mitigation]

## Implementation Notes

### Suggested Approach
[High-level implementation strategy based on research]

### Areas Requiring Careful Inline Analysis
[Specific areas that need thorough inline analysis during implementation — complex integrations, security-sensitive paths, performance-critical logic]

### Critical Implementation Considerations
[Important technical details from research that must be considered]
```

## Specification Frontmatter Fields

The spec template includes these YAML frontmatter fields, consumed by sdd-flow and related phases. Populate them thoughtfully based on the research foundation:

- **`review_panel:`** — The specialist reviewers to convene during spec-review-panel: **only those whose area this change touches, and at most three.** Two values sit outside the three and are never chosen by hand: `agent-security`, which `agent_security:` below appends, and `slice-integrity`, which the panel adds itself for a per-slice spec. Pick by what the spec actually changes, most at risk first:
  - `module-depth` — the change creates or reshapes modules (most specs do).
  - `security` — it handles untrusted input, authentication, authorization, or secrets.
  - `api-contract` — it adds or changes an interface other code or clients call.
  - `data-modeling` — it adds or changes stored data or its schema.
  - `performance`, `reliability`, `cost` — a hot path, a distributed or retrying flow, or high volume.
  - `accessibility`, `privacy` — a user-facing interface, or personal or regulated data.
  A value whose area the change does not touch is left out, however generally useful it is: each specialist reviews only for its area, and an unneeded one adds findings the spec does not need.


- **`cross_cutting_decisions:`** — List of topic labels (snake_case) for any architectural decisions made during this feature that bind future work across the system. Examples: `orchestration_engine`, `vector_store`, `auth_provider`, `primary_datastore`, `logging_format`. Leave empty `[]` if this feature makes no cross-cutting decisions. During planning-complete, the cross-cutting-adr step will extract details for each label from the research/spec and write ADR files under `SDD/adr/`.

- **`agent_security:`** — `auto` (default), `true`, or `false`. Gates the OWASP AI-agent security controls at two points in the flow: the `agent-security` panel value at Step 3c and the agentic-surface lens in the Step 4b code review. The control catalog is `skills/ai-agent-security-review/references/owasp-ai-agent-controls.md`.

  **Agentic-surface detection (resolving `auto`).** Set `agent_security: true` and append `agent-security` to `review_panel:` when the research or the spec you are writing describes any of:
  - a call to an LLM / foundation model (direct API, SDK, or framework);
  - a tool or function definition exposed to a model, or an MCP server or client;
  - agent memory, conversation persistence, or a retrieval (RAG) store that feeds a model's context;
  - message passing between two or more agents, or a model-driven subagent spawn;
  - a model output that drives an action on an external system (shell, HTTP write, payment, deploy, file mutation, message send).

  When none applies, leave `auto` (or set `false` explicitly if the feature merely mentions agents without building one). Set `true` by hand to force the review on regardless of detection; set `false` to suppress it — the user's declaration wins over detection in both directions. `auto` is not a silent skip: it is re-evaluated by the orchestrator at Step 3c, and the specialist runs its own scope gate and short-circuits cheaply when the surface is absent.

  This field is about **agentic** risk — prompt injection, tool over-scoping, memory poisoning, excessive autonomy, Denial of Wallet. Classical appsec stays with the `security` panel value; do not drop `security` because you added `agent-security`.

- **`tracing:`** — `auto` (default), `true`, or `false`. Decides whether the flow checks what the feature really does when it runs — the tree of calls a real request produced — against the tree this spec plans. The check needs the application's tracing foundation, which `/observability-init` installs once per application, outside the flow.

  | `tracing:` | `Observability record:` in your prompt | Tracing for this spec |
  |---|---|---|
  | `false` | — | off |
  | `auto` | `absent` | off |
  | `auto` | `present` | on |
  | `true` | `present` | on |
  | `true` | `absent` | off for what you write — the orchestrator stops the flow at Step 3c and asks the user to change the field |

  **Write `auto`** unless the task description in your prompt, the research, or the approved brief says to force the check on or off; the user's word wins over the default in both directions. Write the value in lowercase; any value outside the three is rejected at Step 3c. **Absent means `auto`.**

  **On:** the spec carries `### Planned call graph` under `## Modules` and, in per-slice mode, a `Traced nodes:` line in every slice (Planning Process → *Planned call graph rules*). **Off:** it carries neither, and says nothing about tracing. The orchestrator makes the binding decision from this field at Step 3c and records it; nothing after that reads the field again.

- **`evals:`** — `auto` (default), `true`, or `false`. Decides whether the flow checks what the model really answers — written examples put to the running application — against cases this spec states. A test cannot do that: it gets the model's answer from a stand-in. Evals need the same foundation tracing does, and they are independent of `tracing:`: either can be on without the other.

  | `evals:` | `Observability record:` in your prompt | The feature has a model in it | Evals for this spec |
  |---|---|---|---|
  | `false` | — | — | off |
  | `auto` | `absent` | — | off |
  | `auto` | `present` | no | off |
  | `auto` | `present` | yes | on |
  | `true` | `present` | — | on |
  | `true` | `absent` | — | off for what you write — the orchestrator stops the flow at Step 3c and asks the user to change the field |

  **"Has a model in it"** is the agentic-surface detection under `agent_security:` above — one detection, used for both fields. Apply it here whatever value `agent_security:` ends up with.

  **Write `auto`** unless the task description in your prompt, the research, or the approved brief says to force evals on or off; the user's word wins over the default in both directions. Write the value in lowercase; any value outside the three is rejected at Step 3c. **Absent means `auto`.**

  **On:** the spec carries `### Evals` under `## Validation Strategy`, a `Sign-off:` line under `### Manual Verification` for each sign-off requirement, and, in per-slice mode, an `Evals:` line in every slice (Planning Process → *Eval rules*). **Off:** it carries none of the three, and says nothing about evals. The orchestrator makes the binding decision from this field at Step 3c and records it; nothing after that reads the field again.

- **`tier:`** — `1`, `2`, or `3`: the delivery tier this spec covers, copied from the approved tier in your prompt. A tier says how much of the feature to build; slices say in what order to build it. Omit the field when the approved tier is `none` (the brief said tiers are not applicable). **Absent means untiered:** every rule applies as it does without tiers. A `tier:` value is never a reason to lower rigour — the same panel, reviews, tests, and site counts apply to whatever the tier builds.

- **`delivery_mode:`** — `whole-feature` (default) or `per-slice`. Controls whether the spec must include a `## Delivery Slices` section and whether downstream phases route through per-slice behavior.

  **Authoring default (new specs):** Set `delivery_mode: per-slice` unless the feature yields fewer than 2 genuine vertical slices — in which case set `delivery_mode: whole-feature` and record a one-line justification inline in the spec (e.g., as a comment in the `## Delivery Slices` section placeholder, or at the top of `## Implementation Notes`). The template above starts from `per-slice` to reflect this recommendation.

  The field is required: a spec without it is malformed.

  `whole-feature` preserves the existing flow exactly; the `## Delivery Slices` section is omitted entirely. `per-slice` opts into vertical-slicing decomposition — a concentrated function threaded end-to-end through every relevant layer per slice; in that mode this body must populate `## Delivery Slices`.

  - **Value validation (binding for every consumer of this field):** the canonical enum is exactly `{whole-feature, per-slice}` (lowercase, hyphenated). A missing field, or any other value (typos like `per_slice`, `PerSlice`, `vertical-thread`, `whole_feature`, etc.) is invalid: fail fast with a clear error naming (a) the SPEC file path, (b) the offending value verbatim, and (c) the canonical enum. Never silently fall through to the default branch. This body surfaces the failure by returning it to the orchestrator and writes no stop note. The same rule applies wherever `delivery_mode:` is read by downstream phases — the implementation phase, the slice handling, sdd-flow Step 4, the slice-integrity reviewers, and the practicality gate below — each consumer either fails fast with the same error shape or delegates to a single shared validation step.

These fields have sensible defaults; populate them intentionally rather than leaving as boilerplate.

## Planning Process

1. **Load Research Foundation:**
   - Read the complete RESEARCH-XXX document. On a next-tier cycle it is a delta: where it says a section is unchanged from the previous tier's research, read that section in the previous document (path in your prompt)
   - Extract all findings, edge cases, and stakeholder inputs
   - Note specific file:line references for implementation

2. **Conform to the Brief:**
   - Its Key decisions, Not doing list, and answered questions are binding; its delivery outline is your starting slice order (you may refine it — you run the slice-practicality gate, which the brief did not).
   - Where research or the feasibility arithmetic forces a departure, make it and record it under `## Deviations from Design Brief`. Never depart silently, and never reopen a question the user has answered.
   - **A change beyond the request stays out** (TIERS → Beyond the request). A Key decision the brief labels `Beyond the request: off` is binding as off: no requirement, edge case, or failure scenario changes what that input does today. Specify it only when the brief's label says `opted in`. A change of that kind that research or a review finding seems to demand is not made: record it under `## Deviations from Design Brief` as a `decision` entry ending `— beyond the request, not specified`, so the owner sees it at the stop after the spec, and leave the spec as the brief says.
   - A module or file area the brief's "What changes where" table does not cover is a `footprint` deviation — record it. So is every new file the spec plans that the table does not name by its own path: the table names each new file, and an area row covers only changes to existing files.

3. **Scope to the Tier (tiered specs only):**
   - Specify the approved tier and nothing beyond it. Start `## Deferred to Later Tiers` from the tier plan's Deferred rows, keeping their `DEFER-XXX` IDs; a deferral you add takes the next free ID with `Came from` = `proposal`. Apply the cut tests in TIERS to anything the research suggests that the brief did not place.
   - **The floor is never deferred** (TIERS → The floor). Whatever it protects is specified in this tier, whichever tier is being built.
   - **A deferred case this tier can reach becomes a real requirement of this tier: its loud failure.** Give it a `FAIL-XXX` entry ("input of kind X is rejected with message Y"), name that ID in the row's `If reached now` column, and implement and test it like any other. In per-slice mode these entries stay out of SLICE-001 (which must be the bare happy path) and are delivered by a later slice of this tier — all of them by its last slice.
   - **Build nothing ahead** (TIERS → Tenet 2). No module, interface member, parameter, option, or dependency may exist because a later tier is expected to need it. Apply the later-tier test to every `MODULE-XXX` entry: with the later tiers deleted from the plan, would this part still be here? If not, remove it. Take the simplest structure this tier's behaviour needs, even when a later tier will have to reshape it.
   - Only behaviour is deferred. Never write a module, interface, or other structure into the Deferred table.

4. **Transform Research into Requirements:**
   - Convert research findings into specific, testable requirements
   - Ensure every edge case from research has a corresponding specification, or — in a tiered spec — a row under `## Deferred to Later Tiers`
   - Map stakeholder needs to success criteria

5. **Define Clear Validation:**
   - Create specific test scenarios for each requirement
   - Include performance benchmarks where applicable
   - Define acceptance criteria for stakeholder sign-off
   - **With evals on, write `### Evals`** and the `Sign-off:` lines, following *Eval rules* at the end of this list.

6. **Plan for Implementation:**
   - Identify which files need to be loaded during implementation
   - Note areas that will require multi-pass inline analysis during the implementation phase
   - Ensure context requirements stay under 40%

7. **Articulate Modules — Prefer Deep Over Shallow:**
   - For every module the feature creates or significantly changes, fill in a `MODULE-XXX` entry under the `## Modules` section.
   - **Interface** means everything a caller must know to use the module correctly — signatures, and also invariants, required call order, error modes, configuration, and performance bounds. Write all of it into `Public Interface`; an obligation left unstated is still part of the interface.
   - **Deep module** (preferred): high leverage — a lot of behaviour per fact of interface a caller must learn. What is hidden is what callers don't have to know — algorithms, state, retries, caching, integration glue, error recovery. Judge by what callers must learn, not by method count or by how long the `Hides` list is.
   - **Shallow module** (avoid by default): a caller must learn about as much to use it as to do the work itself. Apply the **deletion test** — if deleting the module would leave callers making the same call one level down, it is a pass-through. Examples: pass-through wrapper, getter/setter façade with no logic, public method per private field, module that exists only to call one external service with no added behavior.
   - **Seams need two adapters.** Do not introduce a port, plugin point, or injected dependency unless at least two things will sit behind it (typically production + a test stand-in); with one, it is only indirection.
   - If a module must be shallow, fill the `Justification (if shallow)` field. Unjustified shallow modules will be flagged by the `module-depth` specialist in spec-review-panel and should be merged, deepened, or removed.
   - Assign each module a **Risk** tier (low/medium/high) — this drives review depth in code review. High-risk = irreversible, financial, security-critical, regulatory. Low-risk = contained, recoverable, boundary-only.
   - Map every REQ-XXX/EDGE-XXX/FAIL-XXX to at least one module via the `Spec refs:` field — every requirement must have a home.
   - **When the design brief draws a state model — or says `not applicable` for a feature whose requirements plainly move a thing through named states (context load step 6) — write `### State model`** beneath the module entries, as STATE_MODEL §3 says: the brief's diagram and `**Never:**` list unchanged, and every allowed move mapped to a `REQ`, every forbidden one to an `EDGE` stating what the refusal does.
   - **Input boundaries.** For each input on the brief's `Inputs it does not control:` line, write under `### Input Boundaries` one `EDGE` per case of HOSTILE_INPUT §2 that the input can really meet, stating the outcome — a file the code reads: missing, a folder in its place, unreadable or malformed, a symlink; text it splits or names it matches: a separator or whitespace the format does not allow, a look-alike name; a command it runs: failing; an error it prints: a value that would break the output. A case the input cannot meet gets no entry. A case an existing EDGE or FAIL already states is not written twice: cite that id instead; two guards that a test must trip separately stay two entries. Number them in the spec's one EDGE sequence. Where research or the brief settles the outcome, write it. Where neither does, write the outcome HOSTILE_INPUT §2 gives — a failed command is an error, never "none found"; an exception ends in the refusal the spec gives a bad value of that input — and, when the spec gives that input no refusal, the one this feature uses for its other bad input; never an outcome §2 forbids. Mark such an entry `(outcome chosen in planning)` and list it under `## Deviations from Design Brief` as a decision the brief did not make, so the owner sees it at the spec stop (3g). A case whose outcome would change what an input that works today does is beyond the request (TIERS → Beyond the request): leave it out unless the brief opts in to it. Map each to its module like any EDGE, and in per-slice mode list it in the `REQs satisfied:` of the slice that builds and tests that guard — never `SLICE-001`, whose happy path carries no EDGE: the first later slice that uses the reader, or, when only `SLICE-001` uses it, the slice after `SLICE-001`, which then also touches that reader's module.
   - **With tracing on, draw `### Planned call graph`** beneath the module entries, following *Planned call graph rules* at the end of this list. It is drawn here, before the slices, so that step 8 can assign its marked nodes and so that it exists whichever way the practicality gate (step 10) goes.

8. **Define Delivery Slices (per-slice mode only):**
   - Applies only when `delivery_mode: per-slice` is set in the spec frontmatter. In `whole-feature` mode (the default), omit the `## Delivery Slices` section entirely and skip this step.
   - Decompose the feature into ordered `SLICE-XXX` entries, each describing a concentrated function threaded end-to-end through every relevant layer. Use each MODULE-XXX entry's `Spec refs:` as raw material — REQs that span multiple modules are candidate slices.
   - **SLICE-001 must be the thinnest possible end-to-end happy path.** Its only job is to prove the thread exists; resist the urge to put depth or edge cases here.
   - Subsequent slices add capability or harden edges, building on prior slices. Capture the reason for each slice's position in `Sequence rationale`.
   - A slice is a vertical thread, not a horizontal layer. Slices that touch only one module when the feature spans multiple are likely horizontal layers in disguise — either widen the thread or justify the single-module slice explicitly in the rationale.
   - REQs may be split across slices; mark partial coverage explicitly (e.g., `REQ-003 (partial: happy path only)`) so later slices can complete them.
   - Every REQ-XXX / EDGE-XXX / FAIL-XXX should be reachable through some slice in the sequence by the time the last slice lands.
   - **With tracing on, give every slice its `Traced nodes:` line** (*Planned call graph rules* → per-slice mode).
   - **With a `### State model`, give every slice its `State moves:` line** (STATE_MODEL §3): every move in exactly one slice's line.
   - **With evals on, give every slice its `Evals:` line** (*Eval rules* → per-slice mode).

9. **Validate `delivery_mode:` value (spec ingestion gate):**
   - Read the `delivery_mode:` field from the spec frontmatter being created (or, when this body runs against an existing spec, the field already on disk).
   - Apply the value-validation rule from the frontmatter prose above: exact match against `{whole-feature, per-slice}`; missing or any other value → fail fast.
   - On invalid value, emit the error: `Invalid delivery_mode value '<value>' in <spec-path>. Allowed values: whole-feature, per-slice. Edit the spec frontmatter and re-invoke the planning body.` Stop processing and return that error to the orchestrator as a failure. Write no stop note — `## Awaiting Slicing Decision` is the practicality gate's block (step 10) and its resume options do not apply to a malformed value.
   - Do NOT silently fall through to the `whole-feature` branch when the value is malformed — that masks user typos and produces silent misbehavior downstream.

10. **Practicality Check (per-slice mode only — the practicality gate):**
   - Applies only when `delivery_mode: per-slice` is set. Skip otherwise.
   - After Step 8 has populated `## Delivery Slices`, evaluate whether the slicing produced is meaningful. Run these four boolean heuristics against the spec's `## Modules` section and the candidate slice set:
     1. **Single-MODULE touch-set.** Only one `MODULE-XXX` entry exists for the feature, OR every candidate slice's `Modules touched` field lists the same single module.
     2. **No thinner happy path.** The only honest decomposition producible is "build all of it, then test it" — i.e., SLICE-001 cannot be made thinner than the whole feature without losing end-to-end reachability.
     3. **Universal-slice REQ touch.** Every `REQ-XXX` in the spec is touched by every plausible slice — i.e., the slices are not actually decomposable, they all carry the same REQ load. **Disable this heuristic when the spec has exactly one REQ (resolves L-1):** with a single-REQ spec, every slice trivially touches that REQ, and heuristic 3 would fire spuriously regardless of whether slicing is meaningful. The single-REQ case is already covered by heuristic 4 (single concentrated function) and, if applicable, heuristic 1 (single-MODULE touch-set). Skip heuristic 3 for single-REQ specs to avoid the vacuous-trigger.
     4. **Single concentrated function.** The feature, examined honestly, has exactly one concentrated function and no candidate slice expresses a different concentrated function.
   - **Qualitative-judgment escape:** if all four boolean heuristics return false but qualitative judgment is that slicing is impractical anyway, that escape may fire — but the `<reason>` text MUST begin with the literal prefix `Qualitative judgment: ` so the audit trail can distinguish boolean firings from free-form ones.
   - **When the gate fires (any heuristic returns true OR the qualitative escape applies):**
     - Set `delivery_mode: whole-feature` in the frontmatter, and replace `## Delivery Slices` with the single line `Slicing not applicable: <reason citing the firing heuristic or "Qualitative judgment: <specific concern>">` — the one-line reason the user is shown. Remove the slices' `Traced nodes:` and `Evals:` lines with them. Write no stop note.
     - Say in your bounded return that the gate fired, quoting that line. The flow goes on with whole-feature delivery.
   - When none of the heuristics fire and qualitative judgment is that slicing is meaningful, proceed with the populated `## Delivery Slices` section — no halt, no annotation.

11. **Run the Feasibility Arithmetic Self-Check:**
   - Applies only when the `### Quantitative Ledger` table has at least one row of kind `goal`. If the ledger says `No quantitative goals or constraints.`, skip this step — do not manufacture a check.
   - For each `goal` row, take every constraint named in its `Bears on` column and do the arithmetic: does the headroom the constraint permits cover the movement the goal requires? Convert to a common unit first; a unit mismatch is itself a finding.
   - If any goal needs more headroom than its constraints permit, the spec is internally contradictory — effective and compliant are mutually exclusive. Do NOT write the spec around it. Resolve it now: relax the constraint, lower the goal, or specify a different mechanism, and record which you chose in `## Implementation Notes`.
   - If a goal's `Bears on` column is empty because no constraint was written down, re-read the Non-Functional Requirements before accepting that — an unstated cap that shows up later as an eval criterion is the same failure, discovered more expensively.

12. **Leave the plugin's own files to the plugin.** `evals/run.py` and the files `/observability-init` rendered are tested where their templates are made. Write no requirement for what one of them does by itself — that the eval run runs each case three times, reports an unreachable model, uploads, or replaces secrets; cite EVALS or the tracing standard instead. A rule this feature's own code must keep on such a path is the spec's as usual: `evals/task.py` raising `Unavailable` when the model cannot be reached is one.

### Planned call graph rules (tracing on only)

Steps 7 and 8 apply these when tracing is on for this spec (the table under `tracing:` above). When it is off, write no `### Planned call graph` and no `Traced nodes:` line.

- **One tree per entry point the feature adds or changes** (step 7), under `## Modules`: the entry point at the top, and beneath it what it calls, in call order, down to every call to a model and every call that leaves the process. The whole tree is there so a reader can check the design; ordinary functions in it are left unmarked and are never compared with anything.
- **Naming nodes.** A call that crosses into a module is written as that module's `Public Interface` names it. A step inside a module — the model and external calls usually are, since they are what a module hides — is named for what it does; it needs no interface entry and does not make the module's interface any larger.
- **Mark every node of the three traced kinds** the tracing standard defines. A review later compares each marked node with what a real run recorded, so write each mark in the form a trace will show:
  - **`[entry: …]`** — for an HTTP route, the method and the route's path exactly as the framework will register it: `[entry: POST /uploads]`, `[entry: GET /items/{item_id}]`. For a queue consumer, a scheduled job, or a command, the dotted name of the function that is the entry point: `[entry: app.jobs.nightly_digest]`.
  - **`[LLM, max N calls]`** — `N` is the most calls to a model the application makes at this node in one request, counting its own retries (each is a call of its own; retries an SDK makes inside one call are not). The review holds one request to the sum of these maxima for its entry point, so state the real ceiling, not a hope.
  - **`[external: X]`** — `X` is the system the call reaches, named as a trace names it: the database's or message system's own name (`postgresql`, `redis`, `kafka`), otherwise the host (`api.stripe.com`). When the host comes from configuration, name the system and the setting that holds its address (`object store, host from BLOB_ENDPOINT`). The HTTP request a model SDK makes belongs to its LLM node; do not mark it separately.
- **`not exercised in tests: <reason>`** — add it inside the mark of an external or LLM node only when no test can drive that call for real, because no test instance of the other system exists. The review skips such a node and says so. It is not for a node a test merely does not cover yet: that is a test to write, and the review will ask for it.
- **Per-slice mode — assign every marked node to a slice** (step 8). Each `SLICE-XXX` entry gets a `Traced nodes:` line listing the marked nodes that slice brings into existence, each with its kind. Every marked node appears in exactly one slice's line: the slice whose code first makes that call — whether or not a test can drive it, so a `not exercised in tests` node is assigned like any other. A slice that brings none writes `none`. A slice is later reviewed against its own nodes and those of the slices before it, so a node assigned too early is a finding against a slice that could not have built it.
- **Whole-feature mode** has no slices and no `Traced nodes:` lines; the whole graph is checked in the one code review.
- A feature that adds or changes no entry point, model call, or external call still gets the sub-section, with the single line `No entry point, LLM call, or external call is added or changed.`

### Eval rules (evals on only)

Steps 5 and 8 apply these when evals are on for this spec (the table under `evals:` above). When they are off, write no `### Evals`, no `Sign-off:` line, and no `Evals:` line. One bullet applies either way: *Harvested cases*, whenever your prompt has a `HARVEST:` line. EVALS is the definition — what an eval is, the two kinds, what a case must be; this section says only where each thing goes in the spec.

- **Find the requirements about what the model says.** Go through every entry with an ID — `REQ`, `PERF`, `SEC`, `UX`, `EDGE`, `FAIL`, and any other family the spec uses — and ask whether it can be shown true or false only by reading a real answer of the model: what the answer contains or leaves out, its form, its length, its language, a refusal, which tool the model chose. The family does not decide it: `PERF-001: an answer has at most 100 words` is one. A requirement about what the code does with an answer is an ordinary requirement with an ordinary test.
- **What the eval run itself does is not a requirement of this spec.** The runner, `evals/run.py`, is the plugin's template (EVALS §3) — running every case three times, the verdicts, the outcome when the model cannot be reached, the upload, the replacing of secrets. Cite EVALS for it; write requirements for what this feature builds: the application, the cases, `evals/task.py`, and `evals/checks.py`.
- **Each one is met in one of the two ways EVALS §1 gives — all of it:** at least one hard eval, or a sign-off requirement with a judged eval, and between them every part of what the requirement promises. A hard eval on one part leaves the rest unmet until something checks it. Prefer hard, and split a requirement that is part rule and part judgement into a hard eval for the part and a judged one for the rest — the template's `REQ-005` is that case.
- **The brief's decision is binding.** When the design brief has a Key decision on how quality is judged, a behaviour it says is checked by rule gets a hard eval, and one it leaves for the user to accept is a sign-off requirement. Departing from it is a deviation like any other (`## Deviations from Design Brief`).
- **One row per eval in the table, and its cases beneath** (step 5), by EVALS §2. An eval's ID is used once in the application (EVALS §2): when the application's repository has an `evals/cases.jsonl`, number this spec's evals on from the highest `EVAL-` number in it; otherwise from `EVAL-001`. On a re-plan, read the `### Evals` of the spec you are replacing before you overwrite it: an eval you keep keeps its ID and its cases their numbers — some are already built — and a new eval takes a number above every ID in that spec as well as in the file, so an eval that was planned and never built does not lose its ID to a new one. No two evals of this spec share an ID. Number an eval's cases from 1. Write each input by the names the entry point takes it under, in full. A hard case states what the output must contain and must not contain in words a rule can apply; when only code can decide it, say exactly what that code computes. A judged case states its rubric. Write no known-bad or known-good answers: the implementer writes those beside the case, and the review checks them.
- **A sign-off requirement gets its line** under `### Manual Verification`, in the template's exact form, starting `- [ ] **Sign-off: <ID>**`: the flow finds these lines by that start, and stops at the final commit for each. Name there the judged eval whose scores and outputs the user will read. A requirement with a hard eval for every part of it gets no line.
- **Per-slice mode — assign every case to a slice** (step 8). Each `SLICE-XXX` entry gets an `Evals:` line. Every case of every eval is in exactly one slice's line: the first slice after which the application can pass it. Name a whole eval by its ID and part of one with its cases (`EVAL-003 (case 1)`). A slice that brings none writes `none`. From that slice on, every review runs the case again, so a case assigned too early fails a slice that could not have passed it.
- **Whole-feature mode** has no slices and no `Evals:` lines; every case is run in the one code review.
- **Tiered spec:** evals cover what this tier specifies. A deferred behaviour gets none.
- **Harvested cases.** When your prompt has a `HARVEST:` line, it names harvest files (written by `/eval-harvest`) and the cases still open in each, by trace; the approved brief's `## Harvested eval cases` says what happens to each (EVALS §2, *A case harvested from a real trace*). **Adopt:** the case becomes a case of `### Evals` — its input, its "must contain" and "must not contain" or its rubric, and its kind exactly as the file has them. It goes under a requirement **of this spec** that states the behaviour the case's `Requirement` line describes — a requirement ID there belongs to the spec it names, not to this one, so go by the behaviour that line states in words, and when no requirement of this spec states it, state it as a new one first. Write `*(harvested: <the harvest file's path>, trace <id>)*` after the case's number. **Defer** or **drop**, and any case at all with evals off: write its line under `## Validation Strategy` in EVALS §2's form.
- A feature with a model in it and no requirement about what the model says still gets the sub-section, with the single line `No requirement of this feature is about what the model says.`

## Deliverable Expectations

A complete specification must have:

- ✓ All template sections filled with specific, actionable content
- ✓ Every research finding reflected in requirements or edge cases — or, in a tiered spec, recorded under `## Deferred to Later Tiers`
- ✓ Clear, measurable success criteria
- ✓ Specific test scenarios for validation
- ✓ Implementation guidance with context management plan
- ✓ Risk assessment and mitigation strategies

## Quality Checklist

Before considering the specification complete:

- [ ] All research findings are incorporated, or recorded under `## Deferred to Later Tiers` (tiered specs)
- [ ] `## Deviations from Design Brief` is present, and is `None.` only if the spec matches every binding part of the brief
- [ ] No requirement changes what input that worked before does unless the request asks for it or the brief records the opt-in (TIERS → Beyond the request)
- [ ] Tiered spec: `tier:` matches the approved tier; every Deferred row is behaviour, not structure; every deferred case this tier can reach has a `FAIL-XXX` named in its row; nothing the floor protects is deferred; no module or interface member exists only for a later tier
- [ ] Requirements are specific and testable
- [ ] Edge cases have clear expected behaviors
- [ ] Failure scenarios include recovery approaches
- [ ] Context requirements are documented
- [ ] Validation strategy covers all requirements
- [ ] Implementation notes provide clear guidance
- [ ] Best practices have been researched inline as needed
- [ ] Architectural decisions are documented with rationale
- [ ] Every module has a `MODULE-XXX` entry with Interface, Hides, and Risk filled in
- [ ] No shallow modules without explicit justification
- [ ] Every REQ-XXX / EDGE-XXX / FAIL-XXX is mapped to at least one module
- [ ] Every input on the brief's `Inputs it does not control:` line has its `### Input Boundaries` cases, each with its outcome
- [ ] If `delivery_mode: per-slice`, the `## Delivery Slices` section exists and is populated with at least one `SLICE-XXX` entry
- [ ] If `delivery_mode: per-slice`, every slice declares Concentrated function, REQs satisfied, Modules touched, Acceptance check, Try it, and Sequence rationale
- [ ] If `delivery_mode: per-slice`, SLICE-001 is the thinnest possible end-to-end happy path
- [ ] If `delivery_mode: per-slice`, slices are ordered by delivery sequence and each REQ-XXX / EDGE-XXX / FAIL-XXX is reachable through some slice by the last slice
- [ ] If `delivery_mode: whole-feature`, the `## Delivery Slices` section is omitted
- [ ] Every requirement that targets or constrains a quantity states the number and its unit — no qualitative stand-ins ("appropriately", "meaningfully", "significantly")
- [ ] `### Quantitative Ledger` is populated with every goal and constraint the spec asserts, or carries the single line `No quantitative goals or constraints.`
- [ ] Each `goal` row's `Bears on` column names the constraints acting on it, and the arithmetic clears — no goal requires more headroom than its constraints permit
- [ ] `agent_security:` is populated, and when the feature has an agentic surface the value is `true` and `review_panel:` includes `agent-security`
- [ ] `review_panel:` names only specialists whose area this change touches — at most three, not counting `agent-security` and `slice-integrity`
- [ ] Every new file the spec plans is named by its own path in the brief's "What changes where" table, or recorded under `## Deviations from Design Brief`
- [ ] `tracing:` is `auto`, `true`, or `false`
- [ ] Tracing on: `### Planned call graph` has one tree per entry point the feature adds or changes; every entry point, LLM call, and external call in it is marked in the form *Planned call graph rules* gives; every LLM node states its maximum; a `not exercised in tests` mark carries its reason
- [ ] Tracing on, `delivery_mode: per-slice`: every slice has a `Traced nodes:` line, and every marked node is in exactly one of them
- [ ] Tracing off: the spec has no `### Planned call graph` and no `Traced nodes:` line
- [ ] `evals:` is `auto`, `true`, or `false`
- [ ] Evals on: `### Evals` exists; every requirement about what the model says has a hard eval, or a judged eval and a `Sign-off:` line in the template's form; every case has its input written out in full; every hard case says what the output must and must not contain; every judged case has a rubric
- [ ] Evals on, `delivery_mode: per-slice`: every slice has an `Evals:` line, and every case is in exactly one of them
- [ ] Evals off: the spec has no `### Evals`, no `Sign-off:` line, and no `Evals:` line
- [ ] Each case on the `HARVEST:` line: in `### Evals` marked `*(harvested: <path>, trace <id>)*` under a requirement of this spec, or a `deferred:`, `dropped:`, or `not adopted, evals off:` line under `## Validation Strategy` — as the brief's `## Harvested eval cases` says

---

Begin specification creation now using the research foundation. Create the `SDD/requirements/SPEC-[###]-[feature-name].md` document and systematically transform research into executable specification.
