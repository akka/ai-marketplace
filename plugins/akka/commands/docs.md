---
description: Generate or refresh rendered project documentation (the implementation docs and the project Story; `story` for the Story alone), then verify it against the content-governance exit-condition family (language, completeness, tone, Story).
handoffs:
  - label: Re-run Conformance
    agent: akka.specify
    prompt: Re-check the build against all exit conditions and report the plain summary.
    send: true
---

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Instructions

The instructions for this command come from the installed Akka CLI, so they
match the CLI that carries them out.

1. Get this command's instructions from the CLI. Call the
   `akka_sdd_instructions` MCP tool with `name` set to `docs` when the tool is
   available; it answers with the path of the instructions file. Otherwise run
   `akka specify instructions docs`, which prints that path.
2. If `akka` is not on PATH, the Akka CLI is not installed. Stop, and tell the
   user to run `/akka:setup`, which installs it. If `akka` prints the
   `akka specify` help instead of a path, the installed CLI is older than
   3.0.87, because an older CLI answers a command it does not know that way.
   Stop, and tell the user to run `/akka:setup`, which upgrades it. If `akka`
   reports an error, show the error to the user and stop.
3. Read the instructions file and follow it, with the user input above.
