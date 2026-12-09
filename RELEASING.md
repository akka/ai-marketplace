# Releasing

## Public release

1. decide the appropriate version and the released CLI it targets; update
   `plugins/akka/cli-version` on `main` if needed
2. trigger the [version-bump](https://github.com/akka/ai-marketplace/actions/workflows/version-bump.yml)
   workflow with the release version to create a PR against `main`
3. approve and merge that PR
4. trigger the [publish-release](https://github.com/akka/ai-marketplace/actions/workflows/publish-release.yml)
   workflow from `main` with the same release version

The publish workflow uses the commit at the tip of `main` when the run is
dispatched. It verifies the committed plugin versions and generated files,
checks CLI compatibility, and publishes from a version tag at that commit.
If a step fails, rerun the same workflow run to use the same commit. A rerun
can reuse an existing tag and release at that commit. It stops if the tag
points elsewhere or if a newer commit is already on `stable`.

Step 4 is what customers on the default `--channel stable` see. The
`stable` tag is a floating pointer maintained by this repo; moving it is
what puts a new release of the marketplace assets in front of every
customer's next `akka specify init`. The CLI mechanism that consumes it
is documented in [cli/docs/specify-staging-channels.md](https://github.com/akka/akka/blob/main/cli/docs/specify-staging-channels.md).

The stable-channel constitution comes from
`https://doc.akka.io/_attachments/constitution.md` — the docs-site
publish pipeline is the release gate for that file. `akka-sdk` does
**not** need a `stable` tag; the CLI only reads its `main` branch when a
caller opts into `--channel edge`.

### The `stable` tag contract

- Always points at a commit on `main` that passes the CLI compatibility check.
- Advanced by the `publish-release` workflow after the CLI compatibility
  check passes. This is one of two places in the repo where a force-push is
  permitted; it is expected for this tag by design.
- To roll back a bad release, re-advance `stable` to the previous release
  commit. Every subsequent `akka specify init` picks up the rollback
  immediately; no CLI upgrade required.

### Pre-release / internal validation

There is no separate `next` branch. Internal contributors and CI use
`--channel edge`, which resolves to `main` for this repo (and to `main`
of `akka-sdk` for the constitution). That is how a change gets
exercised end-to-end before it becomes part of a release; `main` is
where velocity lives, `stable` is where customers live.

If a change must reach customers immediately, merge it to `main`, prepare a
patch version bump, and publish it through the same workflow.

## CLI compatibility

The plugin text tells agents to run `akka` CLI commands. Each marketplace
release targets one released CLI, recorded in `plugins/akka/cli-version`.

- `python3 bin/check-cli-compat.py` downloads that CLI and checks that every
  command and flag the plugin text names exists in it. Pass a version, or
  `--cli PATH` to check an installed binary. The
  [CLI compatibility](.github/workflows/cli-compat.yml) workflow reports
  compatibility problems on pull requests into `main` without failing.
- A release is cut from `main` and passes the check for the CLI the release
  targets.
- `stable` moves only to a release commit that passes the check.
- A patch release follows the same version-bump and publish steps. Keep
  `plugins/akka/cli-version` unless the patch targets a newer CLI.

## Related

- CLI mechanism that consumes `stable`: [cli/docs/specify-staging-channels.md](https://github.com/akka/akka/blob/main/cli/docs/specify-staging-channels.md).
