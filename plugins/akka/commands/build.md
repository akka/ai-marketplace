---
description: Build, test, and run the service locally. This is the local development loop — no platform deployment happens here.
handoffs:
  - label: Inspect Running Service
    agent: akka.inspect
    prompt: Inspect the running service's state and endpoints
    send: true
  - label: Deploy to Platform
    agent: akka.deploy
    prompt: Deploy the service to the Akka platform
    send: true
  - label: Fix Issues
    agent: akka.implement
    prompt: Fix the build/test failures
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
   `akka_sdd_instructions` MCP tool with `name` set to `build` when the tool is
   available; it answers with the path of the instructions file. Otherwise run
   `akka specify instructions build`, which prints that path.
2. If `akka` is not on PATH, the Akka CLI is not installed. Stop, and tell the
   user to run `/akka:setup`, which installs it. If `akka` prints the
   `akka specify` help instead of a path, the installed CLI is older than
   3.0.87, because an older CLI answers a command it does not know that way.
   Stop, and tell the user to run `/akka:setup`, which upgrades it. If `akka`
   reports an error, show the error to the user and stop.
3. Read the instructions file and follow it, with the user input above.
