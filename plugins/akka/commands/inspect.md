---
description: Inspect a running service's runtime state — exercise API endpoints, verify internal state via backoffice, and validate the UI via browser. Spec-driven.
handoffs:
  - label: Build & Run Locally
    agent: akka.build
    prompt: Build, test, and run the service locally
    send: true
  - label: Fix Issues
    agent: akka.implement
    prompt: Fix the issues found during inspection
    send: true
  - label: Review Code
    agent: akka.review
    prompt: Review the implementation against the spec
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
   `akka_sdd_instructions` MCP tool with `name` set to `inspect` when the tool is
   available; it answers with the path of the instructions file. Otherwise run
   `akka specify instructions inspect`, which prints that path.
2. If `akka` is not on PATH, the Akka CLI is not installed. Stop, and tell the
   user to run `/akka:setup`, which installs it. If `akka` prints the
   `akka specify` help instead of a path, the installed CLI is older than
   3.0.87, because an older CLI answers a command it does not know that way.
   Stop, and tell the user to run `/akka:setup`, which upgrades it. If `akka`
   reports an error, show the error to the user and stop.
3. Read the instructions file and follow it, with the user input above.
