---
description: Run the in-scope auditors, print the definition-of-done manifest, and return the engine verdict — READY_TO_SHIP or NOT_READY.
handoffs:
  - label: Fix Blockers
    agent: akka.specify
    prompt: Resolve the exit conditions blocking the ship
    send: true
  - label: Ship for Review
    agent: akka.ship
    prompt: Run the auditors for the review target and, on pass, run the review ship steps
    send: true
---

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

In a project with a `discovery/` folder this command relies on the discovery gates in `akka specify conform`, which need an akka CLI with discovery support. Check first: run `akka specify probes --help`. If its list of commands does not include `findings`, the CLI predates discovery. Tell the person so, name what is missing (the discovery gates and `akka specify probes findings`), and stop, because a spec may rely only on confirmed findings and this CLI cannot check them. Treat an `unknown command` or `unknown flag` error from any `akka specify` call the same way, naming the subcommand or flag. A project without `discovery/` needs neither and skips this check.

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
works on first: the feature the user input names; otherwise call
`akka_sdd_list_specs` and take the only feature, or the one whose folder name is
the current branch's, and ask which when that leaves several. Its idea is the
one in `akka specify idea list --json` whose `spec` is the feature's folder name
(`NNN-name`); an idea is never found from the git branch. When that idea has
`derived: true`, it has no record yet: adopt it with `akka specify ideas adopt
--idea <id>`, then use it. When no idea has it, read the mode with `akka specify
mode`. In À la carte mode, open no run: say in one line that this run is not
recorded, and continue. In Enforced mode, stop: the project's specs and topics
get their ideas once with `akka specify ideas adopt`, and this command runs
after that. Pass the idea's id as `--idea <id>` to the mode check and `idea` to
the run start.

Run `akka specify mode --allows conform`, adding `--idea <id>` when the idea
record found the idea. With a CLI that predates the idea record, add
`--as-engine` when you are carrying this command out as a step of the sequence
`/akka:specify` drives in Enforced mode, rather than because a person invoked
it. It exits non-zero when the project's mode does not permit the command. On a
non-zero exit, print its message verbatim and stop. Do not continue, and do not
work around it. The one exception is a CLI that rejects `--allows` as an unknown
flag: it predates the mode check (older than 3.0.74), so say so and continue
without the check.

With the idea record, Enforced mode runs a station command when the idea's
previous station is done and approved, and the CLI's run start decides;
`/akka:specify` does not drive the sequence. With an older CLI, Enforced mode
gives the sequence to the engine, so a step it sequences is refused to a person
and permitted to the engine. A refusal with a reason of its own, such as
re-running setup, stands either way. The message names the remedy.

**Idea record: open the run.** On a laptop run, call the `akka_run_start` MCP
tool with `station: conform`, `command: /akka:conform`, `idea` set to the idea
found above and `args` set to the user input. Where the tool is not available,
run `akka specify run start --station conform --command /akka:conform --idea
<id> --args "<the user input>" --json`, with the input quoted as one argument. A
run is never started without its idea. It answers JSON: `recorded`, and for a
recorded run its `idea` and `run.id`. Keep both: the last steps use them.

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

## Purpose

`/akka:conform` runs the in-scope auditors and reports whether the feature is
ready to ship. For every machine-checkable exit condition it runs the
condition's auditor — building, testing, linting, or probing as the check
requires — and resolves it to a state. It then prints the same manifest
`/akka:status` shows, and returns a verdict.

The verdict is assessed against the **release** tier, so it covers every
applicable condition at every ship tier — not just the tier you happen to be
shipping to next.

Two commands sit close to this one and are not it:

- **`/akka:status`** prints the same manifest but never runs an auditor.
  Status leaves machine-checkable conditions `open`; conform resolves them.
  Once conform has evaluated, the two agree.
- **`/akka:converge`** diffs the codebase against the spec, plan, and tasks and
  queues unbuilt work. Conform evaluates the exit conditions and reports
  readiness. Neither substitutes for the other.

`/akka:ship` reads this same verdict — in Enforced mode it releases only when
the verdict is `READY_TO_SHIP`.

## The verdict

- **`READY_TO_SHIP`** — every applicable condition is `green` and not stale, or
  covered by an effective waiver.
- **`NOT_READY`** — any other combination.

In a project with a `discovery/` folder, a CLI that predates scoping the
discovery gates in leaves them out in À la carte mode unless exit conditions are
honoured. Check that the manifest lists the `PROC-` discovery gate rows (such as
`PROC-FINDINGS-CONFIRMED`). If it does not, say plainly that the discovery gates
were not evaluated, and do not present `READY_TO_SHIP` as covering them.

A `NOT_READY` verdict says what is blocking and what to do about it:

- conditions `open` with reason `needs-user-action` are waiting on the user;
- conditions `open` with reason `blocked-outside-project` need a tool or policy
  change beyond this project — never treat one as a failure the user caused;
- stale greens need their auditor re-run.

## Outline

1. **Evaluate.** Call `akka_ec_conform` for the project directory, with `idea`
   set to the idea the run was opened for: the one passed to `akka_run_start`,
   or in a console run the `idea` `akka_run_context` answered. Where the tool
   is not available, run `akka specify conform`, adding `--idea <id>` only when
   the output of `akka specify conform --help` lists `--idea`; a CLI without it
   reads every spec. For an idea, the
   discovery conditions on a spec read only the idea's spec, and the results
   are recorded for that idea, which its run's close reads. Without a run,
   pass no idea. This runs
   the available auditors and returns the manifest plus the verdict. It is the
   full CLI pipeline — org floor, project strikes, waivers, sign-offs, and mode
   — so it agrees exactly with `akka specify conform`.

   This is not a cheap call. It executes real builds and probes. Do not run it
   speculatively or in a loop; if the user only wants to see where things
   stand, `/akka:status` is the read-only view.

2. **Report the plain outcome.** Call `akka_ec_summary`, with the same `idea`
   as step 1, and present it to the
   user **verbatim**. It is the user-facing summary, and it contains no
   internal ids or machinery words by construction.

3. **Surface the blockers.** For a `NOT_READY` verdict, list what is blocking,
   each with its user-facing reason and the action it implies. Distinguish the
   two `open` reasons — waiting on the user is a different ask from blocked
   outside the project, and collapsing them sends people to fix the wrong
   thing. Name stale greens as needing a re-run, not as failures.

   Prohibition (NEVER) conditions resolve in their own section of the manifest.
   An unaudited prohibition reds — say so plainly rather than reporting it as
   an ordinary open item.

   Do not restate internal condition ids, check keys, or the words "auditor" /
   "coverage gate" / "adequacy review". Offer *"say 'show details' for the full
   checklist"* for the manifest.

4. **Idea record: the agent's sign-off.** In a console run whose decisions are
   the agent's (see *Idea record: decisions the agent makes*), the agent gives
   the sign-offs a person would give only when they are all that holds the
   verdict: the verdict is `NOT_READY`, every condition waiting on it is `open`
   with reason `needs-user-action` for a person's sign-off, and every other
   applicable condition is met (none failed, none not run, none stale, none
   blocked outside the project). Then, for each condition waiting on a sign-off,
   call `akka_run_decide` with `decision: signoff`, `subject` the condition's
   id, and `reason` saying in one line why it holds. A condition a person
   declined is never signed off. A refusal leaves that condition with a person,
   and the command goes on with the others. After the sign-offs, call
   `akka_ec_conform` once more, with the same `idea`, and report the verdict it returns, as steps 2
   and 3 do. When anything else holds the verdict, sign off nothing: the verdict
   waits on the person, and the run closes as usual. Strikes and waivers stay
   with the person whatever the verdict.

5. **Close the run**. If a run was opened, call the `akka_run_close` MCP tool
   with `run` set to its id, `outcome: ok`, and no outputs. The CLI writes the manifest beside
   the receipt from the recorded conform results, with the engine's verdict.
   Where the tool is not available, run `akka specify run close --run <id> --outcome ok`. Do
   this whatever the verdict: a `NOT_READY` verdict still closes as `ok`,
   because the manifest carries it. On an error, print its message; the verdict
   already reported stands. After the close, read git's status of `.akka/record/`: in a console run, whose shell runs only akka commands, call the `akka_git_status` MCP tool and take the files it lists under `.akka/record/`; otherwise run `git status --porcelain -- .akka/record/`. End the final message with one line naming those files, such as "Record files to commit with your work: .akka/record/<id>/…". This command does not commit the record. When git is not available, the line says the record is in `.akka/record/<id>/`.

6. **Stop and name the ship command**: `/akka:ship`, or `/akka:deploy` on the
   Deploy to Akka lane. Ship is never started automatically.

## Key rules

- Report the verdict the engine returned. Never soften a `NOT_READY`, and never
  infer `READY_TO_SHIP` from a manifest that looks clean — the verdict accounts
  for staleness and waiver effectiveness, which reading states does not.
- The mode does not change the verdict. Conform judges identically wherever the
  exit-condition set is active; only `/akka:ship` acts on the verdict
  differently. Never restate a `NOT_READY` as though it were a pass because the
  project is À la carte — but do say what it means there, because a verdict
  that reads as a blocker when nothing is blocked is its own kind of wrong.
  Report the verdict, then name the consequence: in À la carte, that ship
  proceeds anyway with a recorded override.
- Where the exit-condition set is dormant there is nothing to conform to.
  Say so plainly — the project has no checks set up yet — and do not present a
  `READY_TO_SHIP` over the Akka baseline as though the project had passed a
  definition of done it never defined.
- Never resolve a condition to get a better verdict. Sign-off, strike, and
  waive are the user's decisions to record, not steps to reach `READY_TO_SHIP`.
  The one exception is step 4: in a console run whose decisions are the agent's,
  the agent signs off through `akka_run_decide` when pending sign-offs are all
  that holds the verdict.
- `blocked-outside-project` is not the user's failure. Report it as a missing
  tool or policy change and name what is missing.

## Done When

- [ ] `akka_ec_conform` was called once for the project directory, with `idea` set to the run's idea when a run was opened, and once
      more only after the agent's sign-offs in step 4, and its verdict was
      reported as returned.
- [ ] The plain `akka_ec_summary` was shown to the user verbatim (never
      internal ids or machinery words).
- [ ] For `NOT_READY`, every blocking condition was surfaced with its
      user-facing reason, with `needs-user-action`, `blocked-outside-project`,
      and stale greens distinguished from each other.
- [ ] Any red prohibition was named as a prohibition rather than folded in with
      the ordinary open items.
- [ ] No condition was signed off, struck, or waived in the course of running
      this command, except the agent's sign-offs through `akka_run_decide` in
      step 4, given only in a console run whose decisions are the agent's and
      only when pending sign-offs were all that held the verdict, with no
      condition a person declined signed off and the verdict read again after.
- [ ] The run was opened with `akka_run_start` after the mode check, against the idea found from its feature, and closed with `akka_run_close`, or the CLI was reported as
      predating the idea record.
- [ ] The command stopped and named the ship command; Ship is never started
      automatically.
