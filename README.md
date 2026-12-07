# Akka AI Marketplace

Plugin marketplace for AI-assisted Akka SDK development.

## Installation

### Claude Code (plugin)

```
/plugin marketplace add akka/ai-marketplace@stable
/plugin install akka@ai-marketplace
/reload-plugins
/akka:setup
```

### Antigravity (`agy`)

```bash
agy plugin install https://github.com/akka/ai-marketplace
```

`agy plugin install` does not accept a git-ref pin today, so this command
installs from the default branch. See the version-pinning section below
for the gap this introduces and how to work around it.

### Codex

```bash
codex plugin marketplace add akka/ai-marketplace@stable
codex plugin add akka@akka-ai-marketplace
```

The Codex marketplace is named `akka-ai-marketplace`; the plugin is `akka`.
The `stable` tag must contain this marketplace name. 

Codex can use the same Akka workflow from the `plugins/akka` directory.
That plugin package includes a Codex manifest, an Akka MCP config using
`akka mcp serve --disable-prompt`, and Codex skill aliases for the Akka
workflows.

Invoke Codex skills with `$akka:specify`, `$akka:setup`, or `$akka:plan`.
Where this README shows a Claude Code command such as `/akka:specify`,
use `$akka:specify` in Codex.

### Akka CLI (any AI agent)

If you're using Cursor, Windsurf, VS Code Copilot, or another AI coding agent — or
prefer to set up manually — use the
[Akka CLI](https://doc.akka.io/operations/cli/installation.html):

```bash
# Install the Akka CLI (see link above for all platform)
brew install akka/brew/akka      # macOS

# Initialize your project — use the --agent flag for your editor
akka specify init . --agent cursor
akka specify init . --agent vscode-copilot
akka specify init . --agent claude-code
```

The `--agent` flag controls where commands are installed:

| Agent           | Flag                     | Commands installed to |
| --------------- | ------------------------ | --------------------- |
| Claude Code     | `--agent claude-code`    | `.claude/commands/`   |
| Cursor          | `--agent cursor`         | `.cursor/rules/`      |
| VS Code Copilot | `--agent vscode-copilot` | `.github/prompts/`    |

This produces the same result as the Claude Code plugin: skills, templates,
documentation, and MCP server configuration installed in your project directory.
For Codex, use the repo-local plugin files under `plugins/akka`.

## Getting Started

After installing via either path, run the setup command in your project directory:

- **Plugin:** `/akka:setup`
- **CLI-installed:** `/akka.setup`

It will:

1. Detect your OS and install any missing dependencies (Java 21+, Maven 3.9+, Akka CLI)
2. Configure the Akka download token for Maven
3. Scaffold a new Akka project (or repair/upgrade an existing one)
4. Download SDK documentation and AI context
5. Optionally configure Docker and AI API keys

Zero prerequisites beyond having a supported AI coding agent installed.

## Commands

| Plugin (Claude Code) | CLI-installed        | Description                                              |
| -------------------- | -------------------- | -------------------------------------------------------- |
| `/akka:setup`        | `/akka.setup`        | Set up a complete Akka development environment           |
| `/akka:constitution` | `/akka.constitution` | Create or update the project constitution                |
| `/akka:discover`     | `/akka.discover`     | Gather and confirm the findings a spec rests on          |
| `/akka:specify`      | `/akka.specify`      | Create or update a feature specification                 |
| `/akka:clarify`      | `/akka.clarify`      | Resolve open questions in specs or plans                 |
| `/akka:plan`         | `/akka.plan`         | Generate an implementation plan from a spec              |
| `/akka:tasks`        | `/akka.tasks`        | Break a plan into ordered, testable tasks                |
| `/akka:analyze`      | `/akka.analyze`      | Analyze codebase for patterns and issues                 |
| `/akka:checklist`    | `/akka.checklist`    | Generate implementation or review checklists             |
| `/akka:implement`    | `/akka.implement`    | Execute tasks from the task list                         |
| `/akka:harnesses`    | `/akka.harnesses`    | Generate the enterprise-configuration assets required    |
| `/akka:converge`     | `/akka.converge`     | Queue remaining work the spec and plan still require     |
| `/akka:review`       | `/akka.review`       | Review code against spec and constitution                |
| `/akka:build`        | `/akka.build`        | Build, test, and run the service locally                 |
| `/akka:inspect`      | `/akka.inspect`      | Inspect a deployed service                               |
| `/akka:reliability`  | `/akka.reliability`  | Add or remove resilience-testing instrumentation         |
| `/akka:deploy`       | `/akka.deploy`       | Deploy to the Akka platform                              |
| `/akka:issues`       | `/akka.issues`       | Track and manage issues                                  |
| `/akka:status`       | `/akka.status`       | Show the definition-of-done rollup, read-only            |
| `/akka:conform`      | `/akka.conform`      | Run the auditors and return the ship-readiness verdict   |
| `/akka:ship`         | `/akka.ship`         | Run the auditors and, on pass, run the ship steps        |
| `/akka:mode`         | `/akka.mode`         | Switch between Enforced and À la carte modes             |
| `/akka:docs`         | `/akka.docs`         | Write the implementation docs and the Story              |
| `/akka:visualize`    | `/akka.visualize`    | Generate Mermaid diagrams from a feature's spec and plan |

Visualization is optional. Run `/akka:visualize` explicitly to generate or
refresh diagrams. Spec and plan commands leave diagrams untouched and mention
existing diagrams that may be stale; visualize checks source hashes on its next run.

> **Migrating from `akka-specify`?** The `akka-specify` plugin is still available but deprecated. Uninstall it and install `akka` instead.

## Where the instructions live

Every command in `plugins/akka/commands/` except `setup.md` is a stub. The
stub asks the installed Akka CLI for the command's instructions, through the
`akka_sdd_instructions` MCP tool or `akka specify instructions <name>`, and
follows the file the CLI writes. The instructions and templates are maintained
in the [akka/cli](https://github.com/akka/cli) repository and ship inside the
CLI binary, so the text an agent follows matches the CLI that carries it out.
A change to the instructions is made in akka/cli and needs no marketplace
release. The stubs need Akka CLI 3.0.87 or later.

`setup.md` stays complete in this repository because it installs the Akka CLI.
The CLI carries its own copy of it for the agents that `akka specify init` sets up.
`plugins/akka/templates/` stays for Akka CLI 3.0.86 and earlier, which download
templates from this repository. Template changes are made in akka/cli.

When the marketplace still has to change:
- A station command is added, renamed or removed, because each harness reads the command list from the installed plugin.
- A command's description or hand-offs change, since those drive the slash menu and the suggested next command.
- /akka:setup changes. It installs the CLI, so it has to work before any CLI exists.
- The way harnesses start the MCP server changes, for example its flags.
- A harness is added, or one changes its manifest format.
- The stub itself changes, which raises the minimum CLI version. That should be rare.

## Repository layout — one repo, multiple manifests

The repo root carries several manifests side by side so a single source of
truth ships to every harness. Each harness reads only its own files;
[HARNESSES.md](HARNESSES.md) is the authoritative mapping and this table
must stay in sync with it. This table covers the harnesses that read a
root manifest directly. Cursor and GitHub Copilot in VS Code install
into the workspace via `akka specify init --agent cursor` and
`--agent vscode-copilot` respectively; they do not read a repo-root
manifest.

| Root manifest files | Read by |
| --- | --- |
| `.claude-plugin/marketplace.json` + `plugins/akka/` | Claude Code |
| `plugin.json` + `mcp_config.json` | Antigravity CLI (`agy`) |
| `.agents/plugins/marketplace.json` + `.codex-plugin/plugin.json` | Codex CLI |
| `plugin.json` + `mcp.json` ([Agent Plugins 1.0](https://agent-plugins.org/specification)) | No harness reads these today; additive for future AP 1.0 clients. See the AP 1.0 notes below. |

`plugin.json` at the root does double duty: it is the Antigravity manifest
*and* the AP 1.0 manifest. Antigravity's plugin metadata schema aligns
with `agent-plugins.org/schemas/1.0.0/plugin.schema.json` — the schema
URL is declared inside the file itself — so a single `plugin.json` serves
both harnesses. `mcp_config.json` and `mcp.json` are distinct files
because Antigravity and AP 1.0 look for MCP configuration at different
filenames; both carry the same `mcpServers` payload.

**Agent Plugins 1.0 posture.** The AP 1.0 files are additive: the
`skills/<name>/SKILL.md` tree is the same one the Codex target emits,
so there is no second copy. Commands are out of scope in AP 1.0 v1, so
an AP 1.0 client that ships would reach the workflow through the 24
skills and the MCP toolset, not through `/akka:*` slash commands.

## `/akka:setup` skill — stable path for aliases

The canonical location for the `/akka:setup` skill is
[`skills/setup/SKILL.md`](skills/setup/SKILL.md). `akka.ai/setup` aliases
this path, so link to the repo file rather than copying the content.

## Version pinning — install pins to `@stable` where the harness supports it

Where a harness's install command accepts a git ref, this README and
every downstream install command pin to `stable` (a floating pointer
advanced on each release cut) or a specific `vX.Y.Z` tag:

```
akka/ai-marketplace@stable
akka/ai-marketplace@vX.Y.Z
```

`main` moves ahead of what has been validated end-to-end, so an install
that resolves against `main` can pull an unreleased marketplace against a
released CLI. `stable` and every released `vX.Y.Z` tag are the only refs
safe to install from. The tag-cutting workflow and the `stable`-tag
contract are in [RELEASING.md](RELEASING.md); the CLI mechanism that
consumes them (`akka specify init --channel stable` vs `--channel edge`)
is documented in the Akka CLI docs.

**Harnesses whose installers do not yet support git-ref pinning.**
`agy plugin install` accepts a URL but not a `@ref`, so it installs from the
default branch today. Treat that install as a "when `main` is safe" path —
release cadence is the mitigation, not per-install pinning.

## Attribution

The spec-driven development workflow (specify, plan, tasks, clarify, analyze, checklist,
issues) is built on [SpecKit](https://github.com/github/spec-kit), adapted for the
Akka SDK with MCP tool integration. The build, conform, constitution, converge, deploy, discover,
docs, harnesses, implement, inspect, mode, reliability, review, setup, ship, and status
skills are original to Akka. The visualize skill is adapted from the `diagrams` skill in the
[akka-ext plugin](https://github.com/aklikic/akka-ext-plugin).

## License

See [LICENSE](LICENSE) for details.
