---
description: Discover what a feature or an existing system needs before it is specified, in topics, record every claim as a finding with its evidence, and confirm the understanding with a person.
handoffs:
  - label: Confirm the Understanding
    agent: akka.discover
    prompt: confirm
    send: true
  - label: Write the Specification
    agent: akka.specify
    prompt: Write the specification from the confirmed findings in discovery/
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
   `akka_sdd_instructions` MCP tool with `name` set to `discover` when the tool is
   available; it answers with the path of the instructions file. Otherwise run
   `akka specify instructions discover`, which prints that path.
2. If neither answers with the path of a file, the Akka CLI is missing or older
   than 3.0.87. An older CLI prints the `akka specify` help instead of a path.
   Stop, and tell the user to run `/akka:setup`, which installs or upgrades the
   Akka CLI.
3. Read the instructions file and follow it, with the user input above.
