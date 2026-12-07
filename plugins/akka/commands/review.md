---
description: Review implemented code for Akka SDK best practices, and optionally against spec, plan, and constitution.
handoffs:
  - label: Fix Issues
    agent: akka.implement
    prompt: Fix the issues found in review
    send: true
  - label: Track Issues
    agent: akka.issues
    prompt: Track the issues found in this review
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
   `akka_sdd_instructions` MCP tool with `name` set to `review` when the tool is
   available; it answers with the path of the instructions file. Otherwise run
   `akka specify instructions review`, which prints that path.
2. If neither answers with the path of a file, the Akka CLI is missing or older
   than 3.0.87. An older CLI prints the `akka specify` help instead of a path.
   Stop, and tell the user to run `/akka:setup`, which installs or upgrades the
   Akka CLI.
3. Read the instructions file and follow it, with the user input above.
