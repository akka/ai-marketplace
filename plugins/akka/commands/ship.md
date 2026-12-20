---
description: Run the auditors for every exit condition in scope for the requested ship target (review or release), and on pass run the ship steps the organization declared for that target.
handoffs:
  - label: Fix Blockers
    agent: akka.specify
    prompt: Resolve the exit conditions blocking the ship
    send: true
  - label: Show Manifest
    agent: akka.specify
    prompt: Show the full definition-of-done manifest
    send: true
---

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding.

## Purpose

`/akka:ship` runs the auditors for every applicable exit condition in scope for
the requested ship target, and on pass runs the ship steps the organization
declared for that target. The target argument is REQUIRED. Two targets are
accepted:

- **`review`** — runs the auditors for every applicable exit condition tagged
  `author` or `review`. On pass, runs the organization's review ship steps
  (typically push the branch and open a pull request).
- **`release`** — runs the auditors for every applicable exit condition at any
  tier (`author`, `review`, and `release`). On pass, runs the organization's
  release ship steps (typically deploy to production).

Author-time is a precondition, not a ship target. There is no `/akka:ship
author`.

The author-time conditions are evaluated first, on their own, before any
higher-tier auditor is given a chance. In À la carte mode the gate is advisory
like every other condition: the run continues, every in-scope tier is
evaluated, and the user gets the complete picture to override against.

In Enforced mode a ship that fails them stops right there — the review-time and
release-time checks never run, so a ship that cannot succeed does not first
spend minutes on scanning, dynamic analysis, or live-service probes. The user
sees only the author-time verdict, which is the only one that has been computed.

An active waiver satisfies the precondition exactly as it satisfies any other
condition — a waiver is a person's time-bound, recorded acceptance, not a
bypass.

## Outline

1. **Parse the target from `$ARGUMENTS`.** Read the first argument. It MUST be
   `review` or `release`. If missing, invalid, or anything else, stop and tell
   the user: *"`/akka:ship` requires an explicit target: `review` or `release`.
   For example: `/akka:ship review`."* Do not call the CLI. In a console run,
   close the console's run `failed` with this message, as step 2 says.

2. **Idea record: open the run.** This command keeps a run in the idea's record
   when the akka CLI has one: the `akka_run_start` MCP tool is available, or the
   output of `akka specify run start --help` contains `--station`. A CLI without
   it predates the idea record. With such a CLI, say so once and carry this
   command out as before: skip every step marked **Idea record**, and open no
   run. Call the `akka_run_context` MCP tool first when it is available: it
   answers `{ console, idea, station, run, spec, topic, questions }`, and
   `console: true` means the console started this command. Only without that
   tool, the console started it when `AKKA_RUN_ID` is set in its environment.
   The console has already
   opened the run and enforced the rules for it, so in a console run the run is
   open from the first step: its id is the `run` `akka_run_context` answered.
   Any stop before the normal close, such as a mode-check refusal, a missing
   argument, or a check that needs a tool this run lacks, closes it with
   `akka_run_close`, that `run`, `outcome: failed` and the reason. So in a
   console run: the feature is `akka_run_context`'s `spec` (for
   `/akka:discover`, the topic is its `topic`), and the command never searches
   for one; skip every step that finds, adopts, starts or links an idea, and
   never ask a person a question: wherever this command would ask one, it closes
   the run with `outcome: waiting` and `question` set to the question
   (`--outcome waiting --question "<question>"` on the CLI); the owner answers
   in the console, and the re-run reads the answer from `akka_run_context`'s
   `questions` (`{station, run, question, answer}`) and does not ask it again;
   run the mode check with `--idea` set to the `idea` `akka_run_context`
   answered, and skip it when it cannot run here or no idea is known; open the
   run by calling `akka_run_start` with `command` and `args` only, no `idea` and
   no `station`, and the CLI joins the console's run; close it as usual; and
   skip the carry-on step, because the console moves the idea on. A run with no
   shell for the akka CLI that `akka_run_context` answers `console: false` for
   is not a console run and keeps no record: open no run, ask nothing about
   ideas or lanes, and carry the command out as before the idea record, skipping
   every step marked **Idea record**. Outside a console run, ask each question
   this command would put to a person with the harness's question tool
   (`AskUserQuestion` in Claude Code, its equivalent in Codex or Copilot): one
   question per call, with the recommended answer as the first option; only where
   the harness has no such tool, ask one question per message in plain text,
   never a list of questions. On a laptop run, find the feature this
   command works on first: the feature the user input names; otherwise call
   `akka_sdd_list_specs` and take the only feature, or the one whose folder name
   is the current branch's, and ask which when that leaves several. Its idea is
   the one in `akka specify idea list --json` whose `spec` is the feature's
   folder name (`NNN-name`); an idea is never found from the git branch. When
   that idea has `derived: true`, it has no record yet: adopt it with `akka
   specify ideas adopt --idea <id>`, then use it. When no idea has it, read the
   mode with `akka specify mode`. In À la carte mode, open no run: say in one
   line that this run is not recorded, and continue. In Enforced mode, stop: the
   project's specs and topics get their ideas once with `akka specify ideas
   adopt`, and this command runs after that. Pass the idea's id as `idea` to the
   run start. On a laptop run, call the `akka_run_start` MCP tool with `station:
   ship`, `command: /akka:ship`, `idea` set to the idea found above and `args`
   set to the target. Where the tool is not available, run `akka specify run
   start --station ship --command /akka:ship --idea <id> --args <target>
   --json`. A run is never started without its idea. It answers JSON:
   `recorded`, and for a recorded run its `idea` and `run.id`. Keep both: the
   last steps use them.

   - When it answers `recorded: false`, continue without a run, and say in one
     line that this run is not recorded, with its `reason`.
   - A refusal by rule is an error whose JSON is `{refused, message, remedy}`,
     `refused` naming the rule: `paused`, `limit`, `shipped`, `dropped`,
     `approval`, `order`, `no-idea-enforced`, `idea-unresolved` or `console-run`. Print `message` and `remedy` verbatim and stop.
   - Any other error, one without `refused` (such as no login), does not stop
     the command: continue without a run, and say in one line that this run is
     not recorded.

   **Idea record: a run that fails is closed too.** Once the run is open, every
   way the command ends closes it. When the work fails (a build or tests fail,
   or a step stops the command early), call `akka_run_close` with `run`,
   `outcome: failed` and `error` set to what failed, in one line, then stop.
   Where the tool is not available, run `akka specify run close --run <id>
   --outcome failed --error "<what failed>"`. When the person stops the command,
   close the run with `outcome: stopped`. This holds in a console run too. The
   close step below is for the work's normal end.

3. **Invoke the CLI.** Run `akka specify ship <target>` in the project directory
   (via the shell). This is a dry run: it lists the ship steps and runs none. Capture the output.
   On a laptop run with a run opened, a `release` passes `--idea <id>`, the idea given to the run
   start, here and with `--execute`, so the release reads only that idea's spec, but only when
   the output of `akka specify ship --help` lists `--idea`; a CLI without it reads every spec. Never pass
   `--idea` for `review` or in a console run: the CLI refuses it there, and a console run's
   release is for its run's idea. The CLI:
   - Runs the author-time auditors first; in Enforced mode stops there if any
     of them blocks.
   - Otherwise runs the auditors for every remaining applicable exit condition
     in scope for the target.
   - Reports the verdict (`READY_TO_SHIP` or `NOT_READY`).
   - In À la carte mode, records an explicit override and proceeds even when
     the verdict is `NOT_READY`.
   - In Enforced mode, refuses to run any ship steps unless the verdict is
     `READY_TO_SHIP`.
   - Writes a conformance receipt recording which target was shipped, what was
     verified, and any conditions that remained `open` with their reasons.

   **Confirm before the steps run.** When the CLI listed ship steps, show the person the listing and ask whether to run them, with the question tool (see step 2). Only after a yes, run `akka specify ship <target> --execute`, with the same `--idea <id>` as the dry run when it passed one: it runs the steps in order and records the shipped event. Without a yes, no step runs; close the run as step 5 says with `stopped`. In a console run there is no person to answer in the terminal: close the run `waiting` with `question` set to "Run the listed ship steps for <target>?" (`--outcome waiting --question "<question>"` on the CLI), and leave the answer to the console. The re-run reads the answer from `akka_run_context`'s `questions`: a yes runs `--execute`, and any other answer closes `stopped`.

4. **Report plainly.** Present the CLI output. Do not restate internal condition
   ids, check keys, or the words "auditor" / "coverage gate" / "adequacy review".
   If the steps ran, say so and name the target that was shipped. If the steps were only listed, say that no step ran. If the
   ship refused, say what would unblock it — the reason field on each blocking
   condition is the user-facing action.

   When the refusal came from the author-time precondition, say so explicitly
   and say that the later checks were not run. Do not describe the remaining
   conditions as passing, failing, or outstanding — nothing is known about them
   yet. "Your own checks have to pass before the rest even run" is the honest
   framing.

5. **Close the run** (the last step). If a run was opened, call the
   `akka_run_close` MCP tool with `run` set to its id and no outputs, and set
   `outcome` by what happened:
   - `ok` when the shipped event is recorded: `--execute` ran every step, or the
     CLI reported that no ship steps are defined (it records that event itself).
   - `stopped` when the person chose not to run the listed steps. No step ran.
   - `waiting`, with `question` set to the question in step 3, in a console run
     that stopped at the listing.
   - `failed`, with `error` set to the refusal's reason or the failing step's
     message, when the ship was refused or a step failed.

   Where the tool is not available, run `akka specify run close --run <id>
   --outcome <outcome>`, with `--error "<reason>"` for `failed` and `--question
   "<question>"` for `waiting`. On an error, print its message; the outcome
   already reported stands. After the close, read git's status of `.akka/record/`: in a console
   run, whose shell runs only the akka commands above, call the `akka_git_status` MCP tool and
   take the files it lists under `.akka/record/`; otherwise run `git status --porcelain --
   .akka/record/`. End the final message with one line naming the files it lists, such as "Record files to commit with your work: .akka/record/<id>/…". This command does not commit the record. When git is not available, the line says the record is in `.akka/record/<id>/`.

   With `--execute`, the CLI records the shipped event for the steps it ran. A
   dry run that lists steps records nothing, so it never closes `ok`.

## Key rules

- The target is required. Never invoke the CLI without one.
- Never invent a target. If the user typed only `/akka:ship`, ask which target
  they intended rather than guessing; a console run closes `failed` instead, as
  step 1 says.
- `akka specify ship` runs the auditors; this command never calls `akka_ec_conform`,
  which a console run of Ship is not granted. To say more about a condition
  than the CLI output does, call `akka_ec_summary`, with `idea` set to the run's
  idea on a laptop `release` that passed `--idea`, or `akka_ec_status` for the
  conditions' state without running an auditor.
- Ship steps are org-specific. This command runs the auditors and, on pass,
  hands off to whatever steps the organization declared in its policy.
- The author-time precondition is checked before anything else, in both modes.
  In À la carte mode it is reported and the run continues; in Enforced mode it
  is where the run stops on failure.
- How a condition is judged never depends on the mode. What differs is
  ship-gating (advisory in À la carte, blocking in Enforced) and, as a
  consequence, how much gets evaluated before a blocked ship gives up.
- Where the exit-condition set is dormant, a ship has no definition of done to
  clear and proceeds. Say that the project has no checks set up rather than
  announcing that it passed them.

## Done When

- [ ] The target was parsed from `$ARGUMENTS` and validated as `review` or
      `release`; missing or invalid targets were reported to the user without
      calling the CLI.
- [ ] `akka specify ship <target>` was run with the validated target as a dry run, and `--execute` ran only after a yes from the person; on a laptop `release` with a run, both passed `--idea <id>` when `akka specify ship --help` lists it.
- [ ] The plain outcome was shown to the user, and any blocking conditions
      were surfaced with their user-facing reasons (no internal ids, no
      machinery words).
- [ ] If the refusal came from the author-time precondition, the report said so
      and did not characterize the checks that never ran.
- [ ] Once the target was valid, the run was opened with `akka_run_start` before
      the CLI ran the ship and closed with `akka_run_close` as the last step, the outcome step 5 gives, or the CLI was reported
      as predating the idea record.
