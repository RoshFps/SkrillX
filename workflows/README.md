# Proof workflows

These workflows provide Proof evidence within [SkrillX](../docs/vision.md).
For consumer-specific functional QA workflows, start with
[QA bootstrap](../skills/qa-bootstrap/SKILL.md).

The installer deploys independent producer workflows and an aggregate
scorecard. A workflow file is configuration; only exact-subject provider
evidence can pass a capability.

AI review consolidation uses pinned `actions/download-artifact` v8.0.1.
Self-hosted runners need version 2.327.1 or later for its Node 24 runtime.
The existing artifact pattern, destination, and merged download layout remain
supported. Digest mismatches fail the download; retain that integrity check
when upgrading. Reviewer uploads use the upload action's default archived
format. A successful live AI consolidation run is still required to verify
the provider integration.

SonarQube analysis uses pinned `SonarSource/sonarqube-scan-action` v9.0.0.
Its breaking change removes the Windows `unzip` dependency; this workflow runs
on Ubuntu. Inputs and `SONAR_TOKEN` handling are unchanged.
A successful live SonarQube run is still required to verify the provider
integration.

## Install sets

```sh
python3 /path/to/SkrillX/tooling/install.py --target /path/to/repo
python3 /path/to/SkrillX/tooling/install.py --target /path/to/repo --profile github
python3 /path/to/SkrillX/tooling/install.py --target /path/to/repo --scorecard-badge
python3 /path/to/SkrillX/tooling/install.py --target /path/to/repo --no-actions
```

The default installs Core runtime and Core workflows. `--profile github` adds
the GitHub overlay. `--scorecard-badge` adds the optional Pages publisher.
`--no-actions` installs no workflows and cannot be combined with badge
publishing.

### Core workflows

| Installed file | Workflow / check names | Activation |
| --- | --- | --- |
| `proof-pr-trigger.yml` | `Proof PR Trigger` | Pull-request entry point: no permissions, no secrets, no checkout; the Proof workflows below run from the default branch when it completes |
| `proof-resolve-pull-request.yml` | `Resolve pull request` (reusable) | Looks the triggering pull request up from the API and confirms its head is still the exact triggering commit |
| `proof-scorecard.yml` | `Proof Scorecard` | Always for supported PR events and manual dispatch |
| `repository-validation.yml` | `Validate / repository`, `Validate / docs`, `Validate / ground truth` | Installed validators and repository configuration |
| `change-scope.yml` | `PR Change Scope` | **PR Size / Files & LOC** workflow: measured/limit tables, counted/excluded totals; neutral while advisory, failing when enforced |
| `pr-metadata.yml` | `PR Metadata` | Trusted mutable PR title/body evidence plus a run-bound custom check on the exact candidate head SHA |
| `format-and-lint.yml` | `Format and Lint` | `PROOF_FORMAT_LINT_COMMAND`; the job fails visibly when unset |
| `migration-validation.yml` | `Migration Validation` | `PROOF_MIGRATION_VALIDATION_COMMAND`; the job fails visibly when unset |
| `build.yml` | `Build` | `PROOF_BUILD_COMMAND`; the job fails visibly when unset |
| `unit-tests.yml` | `Unit Tests` | `PROOF_UNIT_TEST_COMMAND`; the job fails visibly when unset |
| `changed-code-coverage.yml` | `Changed Code Coverage` | `PROOF_CHANGED_COVERAGE_COMMAND` |
| `semgrep-ce.yml` | `Semgrep CE` | Installed tested rules; no secret |
| `gitleaks.yml` | `Gitleaks` | Full Git history; no secret |

Repository command workflows accept nonempty `PROOF_*` environment variables
first, then optional repository-owned `.proof/commands.json`. The checked-in
file supports fork PR runs where repository variables are unavailable. Its
`commands` keys are `build`, `unit-tests`, `format-and-lint`,
`migration-validation`, and `changed-code-coverage`; optional `setup` and
`working_directory` correspond to `PROOF_SETUP_COMMAND` and
`PROOF_WORKING_DIRECTORY` (default `.`). The installer does not create or
overwrite this file. The [command configuration guide](../docs/quickstart.md#checked-in-producer-commands-for-fork-ci)
shows the versioned JSON format and validation rules.

Commands execute only in ordinary `pull_request` jobs with a read-only token.
Setup failures and producer failures retain their nonzero exit status.
Setup and producer run as separate Actions steps using the runner's
`--phase setup` and `--phase producer`, so setup writes to `GITHUB_PATH` and
`GITHUB_ENV` take effect before the producer. Local invocations default to both
phases in order. `PROOF_SETUP_COMMAND` is scoped to the setup subprocess and removed from the
producer environment, so nested fixture or consumer checks do not repeat the
outer repository's setup. Build, unit tests, format/lint,
and migration validation always create their named job; an absent command
fails the job so a promoted required context cannot be satisfied by a skipped
producer. Changed-code coverage uses a separate configuration-discovery job;
its producer remains skipped when neither source supplies a command. Selecting
commands does not change repository-selected advisory modes or required checks. Local scans continue to represent absent commands as `NO RESULT`.

Coverage runs use a readable title such as `Coverage check · PR #32`; the
check context stays `Changed Code Coverage` so provider contracts and rulesets
keep matching. A custom coverage command can write its measured results to
`GITHUB_STEP_SUMMARY` to show them on the Actions Summary page. This repository's
`tooling/changed_code_coverage.sh` does that, including failed comparisons and
diffs without measured lines. A successful docs-only run is not a claim of
100% coverage. Changing a workflow updates future runs, not historical titles.

The Unit Tests and Changed Code Coverage workflows set `PROOF_MEASUREMENTS_FILE`.
A command that writes it (for example with `.proof/measurements.py unittest`,
`junit`, or `diff-cover`) gets its test totals or changed-line coverage
packaged and uploaded as the `proof-measurements-<run_id>-<run_attempt>`
artifact. The Validate workflow's repository, docs, and ground-truth jobs do the
same with their own validator counts, uploaded as
`proof-measurements-repository-`, `proof-measurements-docs-`, and
`proof-measurements-ground-truth-` artifacts for that run and attempt. The
Migration Validation workflow also sets `PROOF_MEASUREMENTS_FILE`; a migration
command that writes `{"version": 1, "source": "pull-request-workflow",
"migrations": {"checked": N, "failed": M}}` gets those counts shown. Each job of the `ai-pr-review.yml` template counts
its reviewer's result file with the default branch's `.proof/measurements.py review-findings`
(findings by severity and unresolved `P0`/`P1`) and puts the counts in its
run-bound `proof-<provider>-<run_id>` evidence artifact. The Semgrep CE and Gitleaks workflows count their own JSON reports with
`.proof/measurements.py semgrep` or `gitleaks` and upload only the finding
counts (`findings`: total, critical, high, medium, low, unrated). The CodeQL
workflow counts its SARIF output with `.proof/measurements.py sarif` and
uploads `proof-measurements-codeql-`. The Snyk
workflow's trusted adapter writes the same counts for Snyk Code and Snyk Open
Source into its run-bound evidence artifact. The scorecard dashboard shows these as self-reported, because the
numbers describe the pull request's own code or come from its own commands; they never change a check's
result. Packaging and upload failures only warn, and commands that do not
write the file are unaffected.

Semgrep CE runs its repository-owned rule tests, then `semgrep scan --error`
from the exact pinned container with networking disabled. Every Semgrep scan
passes `--metrics off --disable-version-check`; without the second flag the
update check cannot connect and stalls each scan for over a minute. Gitleaks runs the MIT
CLI from its exact pinned container against complete Git history. Core does not
use a platform token for Semgrep or the separately licensed Gitleaks Action.

### GitHub profile workflows

| Installed file | Workflow / check | Activation |
| --- | --- | --- |
| `codeql.yml` | `CodeQL` | `PROOF_CODEQL_LANGUAGES` |
| `dependency-review.yml` | `Dependency Review` | `PROOF_DEPENDENCY_REVIEW_ENABLED=true` |
| `github-secret-protection.yml` | `Secret Scan` / published `GitHub Secret Scan` | Optional `SECURITY_SETTINGS_TOKEN` and enabled platform settings |
| `dependabot-verification.yml` | `Dependabot Verification` | Optional `SECURITY_SETTINGS_TOKEN` and enabled platform settings |
| `artifact-provenance.yml` | `Artifact Provenance` | Release/dispatch attestation only; not PR or scorecard evidence |

`codeql.yml` passes CodeQL a `paths-ignore` list for the Semgrep rule test
fixtures (`.proof/semgrep-tests/fixtures`, `security/semgrep/tests/fixtures`
and the demo's copy). Those files disable TLS certificate verification on
purpose so the TLS rules can prove they fire; every other path is analyzed.

### Optional reporting workflow

| Installed file | Workflow | Activation |
| --- | --- | --- |
| `proof-scorecard-badge.yml` | `Proof Scorecard Badge` | GitHub Pages uses GitHub Actions; `PROOF_SCORECARD_BADGE_ENABLED=true`; `PROOF_SCORECARD_BADGE_PAGES_MODE=dedicated`; private or internal repositories also set `PROOF_SCORECARD_BADGE_PAGES_ACCESS=private` |

This workflow is not a provider, capability, or required check. It owns the
complete Pages deployment in `dedicated` mode; integrate the renderer into an
existing site workflow instead when the repository already uses Pages. The
site is uploaded with pinned `actions/upload-pages-artifact` v5.0.1.

The workflow passes `PROOF_SCORECARD_BADGE_PAGES_ACCESS` to the
reconciler, which checks live repository visibility before reading evidence or
rendering. Public repositories leave the variable unset or set to `public`.
Private and internal repositories require the variable set to `private` and a
GitHub Pages API response confirming the site is not public; unknown visibility
or an unverifiable destination blocks publication. The variable requests a
check; it does not create or secure a Pages site. See the
[private repository guidance](../docs/quickstart.md#reporting-for-private-repositories)
for setup and migration steps.

The settings probes use trusted, no-checkout `workflow_run` workflows.
Give `SECURITY_SETTINGS_TOKEN` only repository Administration read and Secret
scanning alerts read access. Missing or insufficient access publishes skipped
exact-head checks; it never passes the capability.

The release attestation workflow requires an artifact supplied by dispatch
input or `PROOF_ARTIFACT_PATH`. `PROOF_ARTIFACT_BUILD_COMMAND` is
optional. The workflow does not emit the nested artifact evidence contract or
invoke a release scorecard, so it is not yet a fully runnable Proof
artifact-provenance path.

## Scorecard flow

PR scope and scorecard metadata jobs use the workflow-file commit
(`github.workflow_sha`) for their trusted runtime and policy on
`workflow_run` and manual runs. This keeps newly installed helpers
available even when a PR still reports an older base commit. `Proof PR
Trigger` accepts PR `edited` events so metadata can be refreshed after a
runtime update.
The scorecard's `pull_request_review` trigger retains the event base commit:
review workflows run on a PR merge ref, which is not a trusted runtime source.
See GitHub's [workflow context](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts#github-context)
and [event semantics](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_run).

Each job records the actual checked-out runtime/policy SHA in its summary.
Event base/head SHAs remain comparison inputs; source-binding `base_sha` and
the evidence collector's `--trusted-base-revision` retain their existing PR
comparison and provider-verification meaning, independently of runtime checkout.
The trusted metadata helper fetches full Git ancestry into a fresh bare
repository through the base repository's PR ref and verifies the exact event
base/head commits. It uses ephemeral authentication for private repositories
without persisting credentials or checking out candidate code.

Scope inspection reads Git objects directly. Candidate policy validation reads
only `.proof/policy.yaml`, after verifying its parent tree, regular
non-executable blob mode, and 1 MiB size bound. The trusted parser validates the
materialized data; scorecard enforcement continues to use the trusted base
policy. Candidate hooks, submodules, and executable runtime are not run by
these metadata jobs. A moving PR head fails the binding check and requires a
new event or rerun.


```text
provider workflows in parallel
        -> selected check contracts
        -> exact-head and workflow-run provenance verification
        -> nested provider evidence
        -> deterministic scorecard
        -. optional trusted reconciliation .-> bounded Pages badge/report
```

GitHub blocks `pull_request_target` in public repositories by default, so the
Proof workflows no longer use it. `proof-pr-trigger.yml` is a `pull_request`
workflow with no permissions, secrets or checkout. `proof-scorecard.yml`,
`pr-metadata.yml`, `change-scope.yml`, `snyk.yml`, `fossa.yml`,
`ai-pr-review.yml`, `dependabot-verification.yml` and
`github-secret-protection.yml` start from `workflow_run` when it
completes, which always runs their default-branch files, and resolve the pull
request through `proof-resolve-pull-request.yml` from fields GitHub sets on the
triggering run, never from anything that run produced.

`proof-scorecard.yml` runs as trusted default-branch `workflow_run` code. It checks
out executable runtime only from the trusted workflow revision, reads the exact
PR-head `.proof/policy.yaml` as Git object data through
`.proof/fetch_pr_metadata.py` (no checkout of the candidate tree, so no
pull-request code reaches the runner), and never executes candidate code with
the GitHub token. The FOSSA and Snyk workflows check out the pull-request head
only when `github.event.pull_request.head.repo.full_name == github.repository`,
written on the checkout step itself, so fork heads never share a job with
provider credentials. It waits up to 1,800 seconds, writes paired
timestamped scorecard JSON and Markdown plus timestamped evidence, appends the
Markdown to the job summary, and uploads `.artifacts/proof` as
`proof-scorecard-<run-id>`. Providers switched off through repository
variables are not waited for: `SNYK_CODE_ENABLED`, `SNYK_OPEN_SOURCE_ENABLED`
or `FOSSA_ENABLED` set to `false` (any case), an empty `SONAR_HOST_URL`, or an
empty `AI_REVIEW_COMMAND`. Their rows stay visible as missing evidence with the
recorded reason. Manual QA and native PR reviews are sampled once rather than
awaited. Both scorecard commands pass
`--all-catalog-controls`, so a control the policy explicitly sets to
`not_activated` is published as **Not activated** on the dashboard rather than
collapsing to **Not reported**; those `GRAY` rows never count toward totals.
For pull-request events, the workflow also runs the trusted base PR metadata
validator on the event's title and body. It scores that result on the
`pull-request` subject beside the commit, and it also runs when the PR is
`edited`, so the dashboard's PR Metadata row reflects the current title and
body.

The native **Scorecard Workflow** badge reports whether this workflow ran. The
optional **Latest PR Scorecard** badge reports readiness and passed/active count
from the newest accepted PR artifact. A successful workflow may publish
`ORANGE / ALLOW`; the latest PR badge does not attest current `main`. The Pages
projection includes only aggregate status/counts, PR-size measurements and thresholds, source-run metadata, and a
revision digest. Controls, findings, evidence, reasons, provider data, check
URLs, raw revisions, and source Markdown are excluded from Pages and remain in
the source Actions artifact under normal repository access.

The collector requires the exact check name/head/app, workflow run name/path,
pull-request event, and exact PR-head association. Native Actions checks retain
workflow-suite binding. Custom setting checks instead require their configured
external-ID prefix and details run ID; their PR-head check suite is not equated
with the `workflow_run` workflow's default-branch suite. Missing, skipped,
stale, ambiguous, or unverifiable checks become `NO RESULT`. Same-name checks
from a different GitHub App are ignored; multiple matches from the declared app
remain ambiguous and do not satisfy the control.

## Local versus PR operation

Local scans run the same Core provider contracts against a clean local `HEAD`.
They are fast feedback, not merge authority. Pull-request workflows run in the
repository's controlled Actions environment and provide the evidence consumed
by branch protection.

Do not treat scorecard job success as a pass for every capability. Inspect the
overall `GREEN`, `ORANGE`, or `RED` status and every capability/provider row.

## Optional providers

SonarQube, Snyk, Semgrep AppSec Platform, FOSSA, Codex Code Review, and AI review
adapters are not installed as runnable profiles. A repository must copy a
template (where one is shipped) or supply its own workflow, add the required
credentials/configuration, verify exact check/evidence binding, and make an
explicit provider selection. A credential alone does not activate or satisfy a
capability.

Shipped vendor templates (copy into `.github/workflows/`; see
[docs/providers](../docs/providers/README.md)):

| Template | Workflow / check names | Command ownership |
| --- | --- | --- |
| `sonar.yml` | `SonarQube` / `SonarQube Quality Gate` | Scanner action, then the quality-gate wait action; `SONAR_TOKEN` |
| `snyk.yml` | `Snyk` / `Snyk Code`, `Snyk Open Source` | `workflow_run` after `Proof PR Trigger`: `.proof/adapter.py --data-only` from the default branch runs `snyk code test`, and `snyk test` per static lockfile, against the head checkout read as data; consumers set `SNYK_CODE_ARGS` / `SNYK_OPEN_SOURCE_ARGS`; `SNYK_TOKEN` from the `proof-providers` environment |
| `fossa.yml` | `FOSSA` / `FOSSA` | `workflow_run` after `Proof PR Trigger`: `.proof/adapter.py --data-only` from the default branch runs `fossa analyze --static-only-analysis` then `fossa test` against the head checkout read as data, for the exact revision; consumers set `FOSSA_ARGS` and optionally `FOSSA_ENDPOINT`; `FOSSA_API_KEY` from the `proof-providers` environment; CLI pinned by version and SHA-256 |

The Snyk, FOSSA, and AI PR Review templates never run pull-request code in a
job that holds a provider credential; see
[credential isolation](../docs/providers/README.md#credential-isolation). Each
job posts the provider check for the pull-request head and uploads the same
result as the run-bound `proof-<provider>-<run_id>` artifact with
`.proof/provider_check.py`. It fails its own, differently named job for every
non-passing outcome and puts the standard reason code (`credential-missing`,
`credential-withheld`, `authentication-failed`, `analysis-incomplete`,
`execution-error`, `unsupported-project`, `requires-dependency-resolution`,
`timed-out`, `revision-mismatch`, `configuration-missing`) in the job summary
and the check output.

This repository runs the templates it ships from `.github/workflows/` with
identical content, except those listed in `NOT_INSTALLED` in
`tooling/sync_workflow_templates.py` (`skrillx-setup.yml`,
`security-scanning.yml`, and `soak.yml`), which Dependabot does not see; the
Python demo's installed workflows must also match. Every action uses one pin
across all of them, including the excluded templates.
Dependabot bumps only `.github/workflows/`, so after a pin bump run
`python3 tooling/sync_workflow_templates.py --write` (it parses workflows
with PyYAML from `tooling/requirements-lint.txt`); it copies pin-only changes
into the templates and refuses any other difference or symlinked workflow. The unit tests
fail on drift.

Other templates that are shipped but not installed by any profile:

| Template | Workflow / check names | Activation |
| --- | --- | --- |
| `ai-pr-review.yml` | `AI PR Review` / `AI Engineering Review`, `AI QA Review`, `AI Security Review`, `AI Repo Standards Review` | The `ai-engineering-adapter`, `ai-qa-adapter`, `ai-security-adapter`, and `ai-repository-standards-adapter` providers; `workflow_run` after `Proof PR Trigger`: a repository-owned `AI_REVIEW_COMMAND`, run from the default branch against the head revision read as data, with only `ANTHROPIC_API_KEY` from the `proof-providers` environment, writes each role's result (reference adapter: `tooling/ai_review_claude.py`); jobs are skipped until `AI_REVIEW_COMMAND` is set; each job posts its role's check and puts self-reported finding counts in its run-bound evidence artifact; the consolidation job summarizes and never fails; advisory-only and never promotable |
| `security-scanning.yml` | `Security Scanning` / `CodeQL`, `Dependency Review`, `Semgrep`, `Secret Scan` | Requires `CODEQL_LANGUAGES` (or reusable input `codeql-languages`); organization-style bundle that runs consumer-supplied `SEMGREP_COMMAND` / `SECRET_SCAN_COMMAND` strings against pull-request code on `pull_request` and therefore declares and reads no secrets; FOSSA and Snyk Open Source are not part of it, so use the `fossa.yml` and `snyk.yml` adapter templates above |
| `soak.yml` | `Soak Check` / `Soak Check` | The `repository-soak` provider for the `runtime-soak` capability; runs `SOAK_COMMAND` on a schedule or dispatch; awaiting an environment-evidence producer and collection path; scheduled checks alone do not activate the control |

Codex Code Review is a native GitHub review provider rather than a check-run
workflow. The collector requires the configured bot login and exact reviewed
head SHA. Enable native automatic review in Codex settings; do not create a
workflow that posts synthetic `@codex` comments. AI review controls are
advisory-only and must never be the sole required merge context.

Provider definitions declare these secret names where applicable:

```text
SONAR_TOKEN
SNYK_TOKEN
SEMGREP_APP_TOKEN
FOSSA_API_KEY
```

Keep optional integrations advisory until representative pull requests prove
their availability, exact-subject binding, stable check names, and failure
behavior.

## Required checks

Require only exact observed check names. Core examples are `Validate / repository`,
`Validate / docs`, `Validate / ground truth`, `PR Change Scope`, `Build`,
`PR Metadata`, `Format and Lint`, `Migration Validation`, `Unit Tests`,
`Changed Code Coverage`, `Semgrep CE`, and `Gitleaks`. GitHub
profile examples are `CodeQL`, `Dependency Review`, `GitHub Secret Scan`,
and `Dependabot Verification`. `Artifact Provenance` is release-only and must
not be configured as a pull-request required check.

For PR metadata, require the custom exact-head `PR Metadata` context published
by the workflow. The workflow job itself runs in the trusted base-SHA check
suite and is not the merge context. Workflow-level concurrency is scoped to the
pull-request number, and a newer event cancels any older in-progress metadata
run. The evidence upload outcome is part of the custom-check decision; upload
failure always publishes a failing exact-head check rather than success without
proof. The run-bound artifact also carries the validator's `pr_metadata` detail
(title match and required-section counts, no PR text) when the trusted base
validator emits it.

For `Format and Lint` and `Migration Validation`, configure the repository
command first and verify both success and failure behavior. The job remains
present and fails when its command is absent; this is deliberate protection
against a required context being satisfied by GitHub's skipped-job behavior.

See [ruleset guidance](../rulesets/README.md) before adding contexts.

## Starter workflow

`skrillx-setup.yml` is not installed by the installer. Copy it into a
consuming repository's `.github/workflows/` and run it manually
(`workflow_dispatch`). It downloads `skrillx.pyz` from the pinned release
tag you supply (for example `v2.3.0`), verifies it against the SHA-256 you
supply (published in the release notes), runs
`skrillx init --preview` into the job summary, and, when `apply=true`,
commits the installation to an `skrillx/setup-<tag>` branch and opens a
pull request with `gh`. Discovered repository commands appear in the preview
as `gh variable set` lines; the workflow never writes them into the tree. Its
`components` input defaults to `proof,skills`, matching the starter
installation; add `qa` to adopt QA orchestration explicitly.

The checkout does not persist credentials. The workflow token is exposed only
to the `git push` and `gh pr create` commands, never to the downloaded archive
or to the preview step.

## Optional lifecycle verification

`lifecycle-verification.yml` is installed as a manual (`workflow_dispatch`)
workflow. It builds an isolated verification artifact, runs real Trivy scans,
CycloneDX generation, local ZAP, deployment/runtime probes and a bounded soak,
then separately attests the image and typed receipt. It changes no required
checks or policy defaults. Lifecycle receipt import requires both
`PROOF_LIFECYCLE_ENABLED=true` and `PROOF_SCORECARD_STAGE=lifecycle`. Ordinary PR
scorecards evaluate pull-request development and do not import later-stage
artifact/environment companions. Missing evidence and actual failed
results remain visible. See [lifecycle setup and trust](../docs/providers/lifecycle.md)
for BuildKit, pinned fixture, sandbox, signature and bootstrap requirements.
Cosign is installed with pinned `sigstore/cosign-installer` v4.1.4.

## Independent provenance and Trivy starters

`artifact-provenance.yml` supports exact published release-asset verification
with just a release tag, separately from its compatible native build-provenance
mode. `trivy.yml` supplies independent dependency, IaC and digest-pinned image
scans, with an SBOM for images. Neither starter requires deployment or the
advanced manual `lifecycle-verification.yml` workflow.

**Trivy Repository Dependencies** (`trivy-repository-vulnerabilities`) and
**Trivy Repository IaC** (`trivy-repository-iac`) are optional selectable PR
providers. Existing provider selections and required checks are unchanged.
See [setup and evidence boundaries](../docs/providers/independent-security.md).
