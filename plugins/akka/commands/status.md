---
description: Show a read-only rollup of the definition of done — every exit condition with its state, properties, and open reason — without running any auditor.
handoffs:
  - label: Run Conformance
    agent: akka.specify
    prompt: Run the auditors and report the definition-of-done verdict
    send: true
  - label: Resolve Open Items
    agent: akka.specify
    prompt: Resolve the exit conditions that are waiting on me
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
   `akka_sdd_instructions` MCP tool with `name` set to `status` when the tool is
   available; it answers with the path of the instructions file. Otherwise run
   `akka specify instructions status`, which prints that path.
2. If neither answers with the path of a file, the Akka CLI is missing or older
   than 3.0.87. An older CLI prints the `akka specify` help instead of a path.
   Stop, and tell the user to run `/akka:setup`, which installs or upgrades the
   Akka CLI.
3. Read the instructions file and follow it, with the user input above.
