# Releasing

## Public release

1. decide the appropriate version and the released CLI it targets, and
   create `release/<x.y>` from the newest `main` commit that passes the
   [CLI compatibility](#cli-compatibility) check for that CLI
2. trigger the [version-bump](https://github.com/akka/ai-marketplace/actions/workflows/version-bump.yml) workflow with that branch as
   `base` to create a PR
3. approve and merge that PR
4. use the shell block shown in the PR to create the GH release **and
   advance the `stable` tag** to point at the released commit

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

- Always points at a release commit on a `release/<x.y>` branch, and
  that commit passes the CLI compatibility check.
- Advanced with `git tag -f stable <sha> && git push -f origin refs/tags/stable`.
  This is one of two places in the repo where a force-push is permitted;
  it is expected for this tag by design.
- To roll back a bad release, re-advance `stable` to the previous release
  commit. Every subsequent `akka specify init` picks up the rollback
  immediately; no CLI upgrade required.

### Pre-release / internal validation

There is no separate `next` branch. Internal contributors and CI use
`--channel edge`, which resolves to `main` for this repo (and to `main`
of `akka-sdk` for the constitution). That is how a change gets
exercised end-to-end before it becomes part of a release; `main` is
where velocity lives, `stable` is where customers live.

If a change must reach customers immediately without waiting for the
scheduled release, cherry-pick it onto the current release branch, cut a
patch release from it and advance `stable` as above.

## CLI compatibility

The plugin text tells agents to run `akka` CLI commands. Each marketplace
release targets one released CLI, recorded in `plugins/akka/cli-version`.

- `python3 bin/check-cli-compat.py` downloads that CLI and checks that every
  command and flag the plugin text names exists in it. Pass a version, or
  `--cli PATH` to check an installed binary. The
  [CLI compatibility](.github/workflows/cli-compat.yml) workflow runs it on
  pushes to `release/**` and on pull requests into them. A pull request into
  `main` reports the result without failing.
- A release is cut from a `release/<x.y>` branch. The branch starts from the
  newest `main` commit that passes the check for the CLI the release targets.
- `stable` moves only to a release commit that passes the check.
- A patch release is a cherry-pick onto its release branch. The branch keeps
  its `plugins/akka/cli-version` unless the patch targets a newer CLI.

## Related

- CLI mechanism that consumes `stable`: [cli/docs/specify-staging-channels.md](https://github.com/akka/akka/blob/main/cli/docs/specify-staging-channels.md).
