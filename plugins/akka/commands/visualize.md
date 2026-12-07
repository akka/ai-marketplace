---
description: Generate Mermaid diagrams for a feature from its spec.md (requirement-level views) and plan.md (technical component diagrams).
handoffs:
  - label: Create Plan
    agent: akka.plan
    prompt: Create a plan for the spec
    send: true
  - label: Create Tasks
    agent: akka.tasks
    prompt: Break the plan into tasks
    send: true
  - label: Generate Docs
    agent: akka.docs
    prompt: Generate the project documentation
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
   `akka_sdd_instructions` MCP tool with `name` set to `visualize` when the tool is
   available; it answers with the path of the instructions file. Otherwise run
   `akka specify instructions visualize`, which prints that path.
2. If neither answers with the path of a file, the Akka CLI is missing or older
   than 3.0.87. An older CLI prints the `akka specify` help instead of a path.
   Stop, and tell the user to run `/akka:setup`, which installs or upgrades the
   Akka CLI.
3. Read the instructions file and follow it, with the user input above.
