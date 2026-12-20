---
description: Assess the current codebase against the feature's spec, plan, and tasks, then append any remaining unbuilt work as new tasks to tasks.md so implement can complete it.
handoffs:
  - label: Implement Convergence Tasks
    agent: akka.implement
    prompt: Complete the tasks appended by convergence
    send: true
  - label: Review Implementation
    agent: akka.review
    prompt: Review the implementation now that convergence reports no remaining gaps
    send: true
---

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Before anything else

This command keeps a run in the idea's record when the akka CLI has one: the
`akka_run_start` MCP tool is available, or the output of `akka specify run start
--help` contains `--station`. A CLI without it predates the idea record. With
such a CLI, say so once and carry this command out as before: skip every step
marked **Idea record**, and open no run.

**Idea record: a console run.** Call the `akka_run_context` MCP tool first when
it is available: it answers `{ console, idea, station, run, spec, topic,
questions, sentBack }`, and `console: true` means the console started this command. Only
without that tool, the console started it when `AKKA_RUN_ID` is set in its
environment. The
console has already opened the run and enforced the rules for it, so in a
console run the run is open from the first step: its id is the `run`
`akka_run_context` answered. Any stop before the normal close, such as a
mode-check refusal, a missing argument, or a check that needs a tool this run
lacks, closes it with `akka_run_close`, that `run`, `outcome: failed` and the
reason. So in a console run: the feature is `akka_run_context`'s `spec` (for
`/akka:discover`, the topic is its `topic`), and the command never searches for
one; skip every step that finds, adopts, starts or links an idea, and never ask
a person a question: wherever this command would ask one, it closes the run with
`outcome: waiting` and `question` set to the question (`--outcome waiting
--question "<question>"` on the CLI); the owner answers in the console, and the
re-run reads the answer from `akka_run_context`'s `questions` (`{station, run,
question, answer}`) and does not ask it again; run the mode check with `--idea`
set to the `idea` `akka_run_context` answered, and skip it when it cannot run
here or no idea is known; open the run by calling `akka_run_start` with
`command` and `args` only, no `idea` and no `station`, and the CLI joins the
console's run; close it as usual; and skip the carry-on step, because the
console moves the idea on. A run with no shell for the akka CLI that
`akka_run_context` answers `console: false` for is not a console run and keeps
no record: open no run, ask nothing about ideas or lanes, and carry the command
out as before the idea record, skipping every step marked **Idea record**.

**Asking a person.** Outside a console run, ask each question this command
would put to a person with the harness's question tool (`AskUserQuestion` in
Claude Code, its equivalent in Codex or Copilot): one question per call, with the
recommended answer as the first option. Only where the harness has no such tool,
ask one question per message in plain text, never a list of questions.

**Idea record: decisions the agent makes.** In a console run, the idea's
decisions are the agent's when `akka_run_context` answers `decisions: agent`,
and a person's when it answers `decisions: person`. Only where
`akka_run_context` carries no `decisions`, call the `akka_run_decide` MCP tool
with `ask: true` for the first decision: `allowed: true` means they are the
agent's, and a refusal whose `refused` is `decisions-person` means they are a
person's. While they are the agent's, this command makes each decision it would
otherwise leave to a person and records it with `akka_run_decide`, with
`reason` saying why in one line. A question it would ask is not closed
`waiting`: answer it with `decision: answer`, `subject` the question and `text`
the answer, then go on with that answer. A refusal whose `refused` is
`decisions-person` means the decisions are a person's from then on. Any other
refusal (such as `person-only`, `decision-reversed` or `no-spec`) leaves only
that one decision with a person, handled as this command handles a person's
decision, and the command goes on with its other decisions. A decision in
`akka_run_context`'s `agentDecisions` whose `reversed` is set is not made again:
follow the reversal's `note`. When the decisions are a person's, or
`akka_run_decide` is not available, this paragraph does not apply. Outside a
console run it never applies: never call `akka_run_decide`, and ask the person
(see *Asking a person*).

**Idea record: a station sent back to.** When `akka_run_context` answers
`sentBack` (`{ from, reason, by, at }`), the idea was sent back to this station
from `from`, and `reason` says why. Work on that reason first: read it as the
instruction for this run from `by`, change this station's outputs where the
reason points, and keep what it does not touch. `sentBack` is `null` when no
send-back opened this station's visit.

**Idea record: find the idea.** On a laptop run, find the feature this command
works on first: call `akka_sdd_list_specs` and identify the target feature as
the first step below does. Its idea is the one in `akka specify idea list
--json` whose `spec` is the feature's folder name (`NNN-name`); an idea is never
found from the git branch. When that idea has `derived: true`, it has no record
yet: adopt it with `akka specify ideas adopt --idea <id>`, then use it. When no
idea has it, read the mode with `akka specify mode`. In À la carte mode, open no
run: say in one line that this run is not recorded, and continue. In Enforced
mode, stop: the project's specs and topics get their ideas once with `akka
specify ideas adopt`, and this command runs after that. Pass the idea's id as
`idea` to the run start.

`/akka:converge` is Implement's re-run after a send-back, so its run opens at
the `implement` station. The receipt under `.akka/record/` is the CLI's to
write; it is not a file this command modifies.

**Idea record: open the run.** On a laptop run, call the `akka_run_start` MCP
tool with `station: implement`, `command: /akka:converge`, `idea` set to the
idea found above and `args` set to the user input. Where the tool is not
available, run `akka specify run start --station implement --command
/akka:converge --idea <id> --args "<the user input>" --json`, with the input
quoted as one argument. A run is never started without its idea. It answers
JSON: `recorded`, and for a recorded run its `idea` and `run.id`. Keep both: the
last steps use them.

- When it answers `recorded: false`, continue without a run, and say in one line
  that this run is not recorded, with its `reason`.
- A refusal by rule is an error whose JSON is `{refused, message, remedy}`,
  `refused` naming the rule: `paused`, `limit`, `shipped`, `dropped`,
  `approval`, `order`, `no-idea-enforced`, `idea-unresolved` or `console-run`. Print `message` and `remedy` verbatim and stop.
- Any other error, one without `refused` (such as no login), does not stop the
  command: continue without a run, and say in one line that this run is not
  recorded.

**Idea record: a run that fails is closed too.** Once the run is open, every way
the command ends closes it. When the work fails (a build or tests fail, or a
step stops the command early), call `akka_run_close` with `run`, `outcome:
failed` and `error` set to what failed, in one line, then stop. Where the tool
is not available, run `akka specify run close --run <id> --outcome failed
--error "<what failed>"`. When the person stops the command, close the run with
`outcome: stopped`. This holds in a console run too. The close step below is for
the work's normal end.

## Goal

Close the gap between what a feature's specification, plan, and tasks call for and what the
codebase currently implements. Read `spec.md`, `plan.md`, and `tasks.md` as the **sole
source of intent** (with the constitution as governing constraints), assess the current
state of the code, determine which requirements, acceptance criteria, plan decisions, and
existing tasks are unmet, incomplete, or only partially satisfied, and **append each piece
of remaining work as a new, traceable task** at the bottom of `tasks.md` so that
`/akka:implement` can complete it. This command MUST run only after
`/akka:implement` has run on the current `tasks.md`, and after
`/akka:tasks` has produced a complete `tasks.md`.

This is **not** a diff tool and does **not** track changes. It assesses the present state
of the code relative to the feature's artifacts — no git, no branch comparison, no history.

## Operating Constraints

**APPEND-ONLY, NEVER REWRITE**: The command's **only** write is appending a new
`## Group N: Convergence` section to `tasks.md`. It MUST NOT:

- modify `spec.md` or `plan.md` in any way;
- rewrite, renumber, reorder, or delete any existing task (including tasks from a prior
  Convergence group);
- modify, create, or delete any application code — completing the appended tasks is the
  job of `/akka:implement`.

When the codebase already satisfies everything, the command MUST leave `tasks.md`
**byte-for-byte unchanged** (no empty Convergence header) and report a clean result.

**Constitution Authority**: The project constitution (loaded via `akka_sdd_constitution`)
is **non-negotiable**. Code that violates a MUST principle is the highest-severity finding
and produces a corresponding remediation task. If the constitution is an unfilled template
or unavailable, skip constitution checks gracefully rather than failing.

## Execution Steps

### 1. Initialize Convergence Context

Call the `akka_sdd_list_specs` MCP tool to find features. Identify the target feature's
FEATURE_DIR and verify that `spec.md`, `plan.md`, and `tasks.md` all exist (has_spec,
has_plan, has_tasks must all be true). Derive absolute paths:

- SPEC = FEATURE_DIR/spec.md
- PLAN = FEATURE_DIR/plan.md
- TASKS = FEATURE_DIR/tasks.md

If any of these is missing, STOP with a clear, actionable message naming the prerequisite
command to run (`/akka:specify` for a missing spec, `/akka:plan` for a
missing plan, `/akka:tasks` for missing tasks). Do not produce partial output.

Load the constitution via `akka_sdd_constitution`. If it returns an unfilled template or
is otherwise unavailable, note this and skip constitution checks in later steps.

### 2. Load Artifacts (Progressive Disclosure)

Load only the minimal necessary context from each artifact:

**From spec.md:**

- Functional Requirements (FR-###)
- Success Criteria (SC-###) — include only items requiring buildable work; exclude
  post-launch outcome metrics and business KPIs
- User Stories and their Acceptance Scenarios
- Edge Cases (if present)

**From plan.md:**

- Architecture/stack choices and technical decisions
- Data Model references
- Phases and named touch-points (files/components the plan says will be created or edited)
- Technical constraints

**From tasks.md:**

- Task IDs (to compute the next ID and next group number)
- Descriptions, group structure, and referenced file paths

**From constitution (if not an unfilled template):**

- Principle names and MUST/SHOULD normative statements

### 3. Build the Intent Inventory

Create an internal model (do not echo raw artifacts):

- **Requirements inventory**: one stable key per FR-### / SC-### / user-story acceptance
  scenario (e.g. `US1/AC2`), plus the plan decisions and constitution principles that
  impose buildable obligations.
- **Code-scope map**: from the file paths named in `plan.md` and `tasks.md`, plus a keyword
  search for the concepts each requirement describes, derive the set of source files and
  components in scope for assessment. Bound the assessment to these — do **not** infer
  scope beyond what the artifacts define.

### 4. Assess the Codebase and Classify Findings

For each item in the intent inventory, inspect the current code in scope and produce a
`Finding` only where there is a gap. Classify every finding by **gap type**:

- **`missing`**: the required work is absent from the code entirely.
- **`partial`**: the work exists but does not yet fully satisfy the requirement /
  acceptance criterion / plan decision.
- **`contradicts`**: the code does something that conflicts with stated intent or a
  constitution MUST principle.
- **`unrequested`**: the code contains work not called for by the spec, plan, or tasks
  (surfaced for awareness — converge does **not** delete code, it only appends a task to
  review/justify or remove it).

Each `Finding` records: a stable id, the `source-ref` it traces to, the `gap-type`, a
severity, and a short human-readable description with the evidence (the file/area observed).

**Edge cases:**

- **Little or no code yet**: treat the entire specified scope as `missing` remaining work
  rather than failing.
- **Nothing remains**: produce zero findings and follow the converged branch in Step 7.

### 5. Assign Severity

- **CRITICAL**: violates a constitution MUST principle, or a `missing`/`contradicts` gap
  that blocks baseline functionality of a P1 user story.
- **HIGH**: a `missing` or `partial` gap on a core functional requirement or acceptance
  criterion.
- **MEDIUM**: a `partial` gap on a secondary requirement, or an `unrequested` addition with
  unclear justification.
- **LOW**: minor partial gaps, polish, or low-risk `unrequested` additions.

### 6. Present the In-Session Findings Summary

Before appending anything, output a compact, severity-graded summary (no file writes yet):

## Convergence Findings

| ID | Gap Type | Severity | Source | Evidence | Remaining Work |
|----|----------|----------|--------|----------|----------------|
| F1 | missing  | HIGH     | FR-008 | Example: no append-only guard detected in src/main/java/... when writing tasks.md | Add append-only enforcement |

**Summary metrics:**

- Requirements / acceptance criteria checked
- Plan decisions checked
- Constitution principles checked (or "skipped — template")
- Findings by gap type (missing / partial / contradicts / unrequested)
- Findings by severity

### 7. Append Convergence Tasks (or report converged)

**If there are one or more actionable findings** (`tasks_appended` outcome):

Append to the **end** of `tasks.md`, per the append contract:

1. Scan all existing task IDs; let `M` be the maximum. Determine the next group number `N`
   (highest existing group + 1; headings spelled `## Phase N` in older tasks.md files count too).
2. Write a single new section header `## Group N: Convergence`.
3. Emit one checklist item per actionable finding, ordered CRITICAL/HIGH first, assigning
   zero-padded IDs `T{M+1:03d}, T{M+2:03d}, …`:

   ```markdown
   - [ ] T042 <imperative description> per <source-ref> (<gap-type>)
   ```

   `<source-ref>` traces the task to its origin: e.g. `FR-003`, `SC-002`,
   `US1/AC2`, `plan: storage decision`, `Constitution II`.

   `<gap-type>` is one of `missing`, `partial`, `contradicts`, `unrequested`.

   Constitution-violation tasks MUST be emitted first and described as
   `CRITICAL`.
4. Never reuse or renumber existing IDs. If a prior Convergence group exists, add a new,
   separately-numbered one below it — do not touch the old one.

**If there are no actionable findings** (`converged` outcome):

- Do **not** modify `tasks.md` at all — no empty group header.
- Report: **"✅ Converged — the implementation satisfies the spec, plan, and tasks."**
- Include the summary counts of what was checked.

### 8. Provide Next Actions (Handoff)

- On `tasks_appended`: state how many tasks were appended under which group, and recommend
  running `/akka:implement` to complete them; note that a follow-up converge
  run will find fewer or no remaining items.
- On `converged`: recommend proceeding to `/akka:review` or opening a PR. No
  further implement pass is needed for this feature's specified scope.

### Task events

`/akka:converge` appends tasks and does not run them, so it records no `start` or `tick` events itself. When it hands any part of the assessment to sub-agents, number them `agent-1`, `agent-2` and so on in the order they start, and begin each sub-agent's prompt with the line `[akka-agent: agent-<n>]`; a single agent is `agent-1`. When a finding needs a person's decision, call the `akka_run_task` MCP tool with `run` set to the run id, `task` set to the T-id of the task it concerns, `agent` set to the agent's number, `action: raise`, `text` set to the question on one line, `options` set to a list of options each with `label` and `text`, `recommended` set to the recommended option's label and `owner` set to the role that decides. Do not choose a question id: the CLI assigns the next one and returns it. Where the tool is not available, run `akka specify run task raise --run <id> --task <T> --agent agent-<n> --text <question> --option <label>=<sentence> ... --recommended <label> --owner <role>`. These calls are best-effort and never stop the run: on an older CLI with neither the tool nor the command, carry on as before and say once that task progress is not recorded, unless the command has already said that the CLI predates the idea record. The appended group keeps its `[Ph<n>]` tags and detail lines.

### 9. Close the run

If a run was opened, call the `akka_run_close` MCP tool with `run` set to its id, `outcome: ok`, and
`outputs` set to TASKS as a project-relative path on `tasks_appended`, or to none on
`converged`. Where the tool is not available, run `akka specify run close --run <id> --outcome ok`,
with `--file <path>` for TASKS on `tasks_appended`. On an error, print its message;
the outcome already reported stands. After the close, read git's status of `.akka/record/`: in a console run, whose shell runs only akka commands, call the `akka_git_status` MCP tool and take the files it lists under `.akka/record/`; otherwise run `git status --porcelain -- .akka/record/`. End the final message with one line naming those files, such as "Record files to commit with your work: .akka/record/<id>/…". This command does not commit the record. When git is not available, the line says the record is in `.akka/record/<id>/`.

### 10. Carry on or stop

In a console run, skip this step: the console moves the idea on. If a run was
opened, run `akka specify idea next --idea <idea> --from implement --json`,
where `<idea>` is the `idea` the run start returned. It answers `{ go, next,
reason }`. After `tasks_appended` the idea stays at Implement, so `next` is
`/akka:implement`. When `go` is true, carry on into `next.command` in this
conversation, following its own instructions. Otherwise stop, print `reason`,
and name `next.command` when there is one. Without a run, stop and name the
follow-up command from step 8.

## Done When

- [ ] `akka_sdd_list_specs` returned a valid FEATURE_DIR and `spec.md`, `plan.md`, `tasks.md` were all located (or the command stopped with the correct prerequisite guidance).
- [ ] Constitution was loaded via `akka_sdd_constitution` (or skipped gracefully because it is an unfilled template / unavailable).
- [ ] The intent inventory covers every FR-###, buildable SC-###, user-story acceptance scenario, plan decision, and (if loaded) MUST-level constitution principle in the current artifacts.
- [ ] Every finding traces to an explicit `source-ref` and carries a `gap-type` from {`missing`, `partial`, `contradicts`, `unrequested`}.
- [ ] Constitution MUST violations, if any, are reported as CRITICAL and appear first in the appended task list.
- [ ] Outcome is exactly one of `converged` or `tasks_appended`, reported explicitly.
- [ ] On `converged`: `tasks.md` is byte-for-byte unchanged (no empty `## Group N: Convergence` header).
- [ ] On `tasks_appended`: a single new `## Group N: Convergence` section was appended, task IDs continue from `M+1`, no existing task was modified or renumbered, and no application code was created, modified, or deleted.
- [ ] Next-action recommendation names the specific follow-up command (`/akka:implement` or `/akka:review`).
- [ ] Any sub-agent prompt began with `[akka-agent: agent-<n>]`, and a finding that needed a person's decision was recorded with `action: raise` where the CLI supports it, or the command said once that task progress is not recorded.
- [ ] The run was opened at the `implement` station with `akka_run_start` before any other step and closed with `akka_run_close` at the end, or the CLI was reported as predating the idea record.
- [ ] With a run, the command carried on into `next.command` (`/akka:implement` after `tasks_appended`) only when `akka specify idea next` answered `go: true`; otherwise it stopped, printed the reason and named the next command. A console run carried on into nothing.