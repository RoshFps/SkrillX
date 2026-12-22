# SkrillX

**Move fast. Prove it works.** Shared skills, QA workflows, and Proof checks for
planning, building, testing, securing, and releasing software with AI.

[![Version](https://img.shields.io/github/v/release/RoshFps/SkrillX?label=version)](https://github.com/RoshFps/SkrillX/releases/latest)
[![License](https://img.shields.io/github/license/RoshFps/SkrillX?label=license)](LICENSE)
[![Scorecard Workflow](https://github.com/RoshFps/SkrillX/actions/workflows/proof-scorecard.yml/badge.svg?event=workflow_run)](https://github.com/RoshFps/SkrillX/actions/workflows/proof-scorecard.yml)

SkrillX supports development, QA, security, and release teams.
Skills guide repeatable work, functional QA exercises application behavior,
and Proof connects verification results to policy through revision-bound
checks and readable scorecards. Your repository owns its architecture,
acceptance criteria, and commands.

Maintained by [Roshan Immanuel](https://github.com/RoshFps). See
[NOTICE](NOTICE) and [LICENSE](LICENSE) for attribution.

## Get going in one minute

```sh
git clone https://github.com/RoshFps/SkrillX.git
bash SkrillX/tooling/install-cli.sh   # puts `skrillx` on your PATH
cd /path/to/your/repo
skrillx                                   # prints the quick start
```

On Windows, run the install from **Git Bash** (installed with Git for Windows), not
PowerShell. PowerShell cannot run the `.sh` installer, and `bash` in PowerShell can
point to WSL, which cannot see the Windows checkout path. Inside the cloned folder:

```sh
bash tooling/install-cli.sh           # then open a new Git Bash window
skrillx                               # prints the quick start
```

| Step | Command | What happens |
| --- | --- | --- |
| 1 | `skrillx discover` | Detects languages, build/test/lint commands, workflows, and agent clients. Read-only. |
| 2 | `skrillx init --preview` | Shows every file it would add. Nothing is written. |
| 3 | `skrillx init --yes` | Installs Proof, the starter skills, and QA bootstrap. |
| 4 | `skrillx doctor` | Reports what is installed, configured, and verified, and the next step for each gap. |
| 5 | `skrillx check --html` | Runs the scan and writes an HTML scorecard dashboard. |

`skrillx check --html` writes one offline page that shows what passed, what is
still unverified and the next step for each gap:

![Proof scorecard for the Python demo: 7 of 15 checks passed, 8 unverified](docs/assets/scorecard.svg)

What's new in 2.3.0:

- **Checkpoints.** `skrillx checkpoint plan` shows which checks apply before a
  commit, push or merge, and `skrillx checkpoint run` scans exactly what you
  staged. Needs Git 2.44 or newer. See [checkpoints](docs/checkpoints.md).
- **Lean starter install.** A fresh `skrillx init` adds a small starter set.
  Existing installations keep their current behavior.
- **Safer CI.** No Proof workflow uses `pull_request_target`, and jobs that hold
  credentials never check out code from forks.
- **Clearer diagnostics.** `skrillx doctor` lists all 33 checks with what is
  missing, without running anything.
- **More optional providers.** Signed lifecycle verification, Trivy scans and
  CodeQL default setup.

See the [changelog](CHANGELOG.md#230---2026-12-22) for details.

## What the toolkit brings together

| Component | Purpose | Start here |
| --- | --- | --- |
| Standards | Define expectations for quality, security, and accountable AI use | [AI development policy](policies/ai-development.md) |
| Skills | Guide agents through repeatable development, QA, security, and release work | [Install shared skills](skills/README.md#install-locally) |
| Verification | Produce evidence from tests, functional QA, and scanners | [Set up functional QA](skills/qa-bootstrap/SKILL.md) |
| Proof | Evaluate evidence against policy and expose missing results | [Install and configure Proof](docs/quickstart.md) |
| Providers | Use SonarQube scanner and quality-gate actions; use adapter-owned commands and reason codes for Snyk and FOSSA | [Providers](docs/providers/README.md) |
| Reference app | Exercise installation and runtime behavior | [Reference app](docs/reference-app.md) |
| Measurement — aspiration | Learn whether delivery is improving across the lifecycle | [Vision and maturity](docs/vision.md) |

QA helps shape acceptance criteria and risk coverage, explores behavior, and
feeds failures back into future validation. Quality is shared across the
lifecycle; QA expertise is part of planning and improvement as well as testing.

See [the toolkit vision](docs/vision.md) for the Plan → Build → Validate →
Release → Improve direction and the distinction between available components,
optional integrations, and future work.

## Start here

Choose the entry point above for skills or QA. The demo below introduces
Proof (named Guardrails in v1.0.0); it does not include the newer QA bootstrap and functional-QA
integration listed under [2.2.0](CHANGELOG.md#220---2026-10-17).

Try the embedded Python demo in an isolated directory with Git, Python 3.11+
and a POSIX shell. No account, token, Docker, or paid service is required to
get a scorecard.

> [!NOTE]
> The demo pins **v1.0.0**, released before Guardrails was renamed Proof, so
> its commands use that release's `.guardrails/` and `GUARDRAILS_*` names. The
> next release switches them to `.proof/` and `PROOF_*`.

```sh
demo_workspace="$(mktemp -d)"
git clone https://github.com/RoshFps/SkrillX.git "$demo_workspace/SkrillX"
standards_root="$demo_workspace/SkrillX"
cp -R "$standards_root/examples/python-demo" "$demo_workspace/python-demo"
cd "$demo_workspace/python-demo"

# The embedded demo already has an installation; refresh its shipped runtime.
python3 "$standards_root/tooling/install.py" --target . --refresh-existing --dry-run
python3 "$standards_root/tooling/install.py" --target . --refresh-existing
python3 .guardrails/configure.py --set unit-tests=advisory
export GUARDRAILS_BUILD_COMMAND='python3 -m compileall -q app.py test_app.py tools .guardrails'
export GUARDRAILS_UNIT_TEST_COMMAND="python3 -m unittest discover -s . -p 'test_*.py'"
export GUARDRAILS_WORKING_DIRECTORY='.'

# Local evidence requires a committed, clean HEAD. Identity is demo-only.
git init -q
git add .
git -c user.name='Guardrails Demo' -c user.email='demo@example.invalid' commit -qm 'chore: initialize Guardrails demo'
python3 .guardrails/scan.py
```

The scanner executes the configured demo commands and writes JSON evidence and
a timestamped Markdown report under `.artifacts/guardrails/`. It does not push
anything. Build and unit tests can pass locally; unconfigured commands,
unavailable scanner tools, and GitHub-only checks do **not** become passes.
Expect advisory gaps, not an all-green promise.

A small **illustrative** scorecard (not a live scan or badge):

| Readiness | Capability | Evidence |
| --- | --- | --- |
| 🟢 GREEN | Unit tests | Passed for the exact subject |
| 🟠 ORANGE | Changed-code coverage | No result; advisory |
| 🔴 RED | Build, if enforced | No result; blocks |
| ⚪ GRAY | Artifact provenance in a PR | Not activated |

See the [full illustrative report](docs/examples/sample-scorecard.md),
[status meanings](docs/proof/control-status.md), and
[onboarding guide](docs/quickstart.md) for real-repository setup and troubleshooting.

## Proof model

```text
profile -> capability -> authoritative provider -> exact-subject evidence
                  \---- supplemental providers ----> advisory evidence
```

A capability is an engineering outcome; its authoritative provider produces
the evidence. Supplemental providers stay advisory and cannot satisfy or block
it. Configuration expresses intent, not proof of execution. A missing check is
not a pass.

## Install

The shared [`skrillx` CLI](docs/install.md) is the front door for Proof,
skills, and QA bootstrap: `discover` and `init --preview` are read-only,
`init --yes` installs the selected components and records `toolkit.toml` and
`toolkit.lock.json`, `doctor` reports installed / configured / verified state
without executing anything, `check` explains what ran, failed, and remains
unverified, and `update` refreshes managed files while preserving your edits.
The same code serves the CLI, the `toolkit-setup` skill, and the
`AI Toolkit Setup` starter workflow.

For the underlying installer, [preview and install Core](docs/quickstart.md#1-preview-and-install-core),
then [configure real commands](docs/quickstart.md#3-configure-repository-commands)
and [declare ground truth](docs/quickstart.md#4-declare-repository-ground-truth).
Do not substitute demo commands or no-ops for your application's validation.
The installer copies runtime/configuration and workflow files, not credentials.

## Configure and run

Follow [inspect policy and run](docs/quickstart.md#5-inspect-policy-and-run).
Commit installation and configuration before scanning. Dirty worktrees produce
no-result evidence rather than a passing claim about `HEAD`.
[Setup diagnostics](docs/quickstart.md#diagnose-installation)
inspect setup without executing your commands. Their `configured`,
`action_needed`, and `unverified` states describe
setup, not scan results. Exit zero is not a pass.

## Read PR size and LOC

Open the **PR Size / Files & LOC** Actions workflow and its **Files & LOC
report** job. The report compares the counted changes with the repository's
configured limits and separates excluded changes from the total diff.
The check listed on a PR retains the name **PR Change Scope**.

Large PRs can overwhelm human reviewers. Prefer smaller, focused PRs so
feedback is easier to act on and each change is easier to verify. Size limits
are review aids; staying below them does not establish correctness.

| Measurement | Toolkit default limit |
| --- | ---: |
| Counted files | 12 |
| Added lines | 300 |
| Added + deleted lines | 500 |
| Most added lines in one file | 150 |

These defaults warn only. The report states whether the consuming repository
uses advisory or enforced mode; a within-limit row is not proof that the PR's
other checks passed. Thresholds and excluded paths are defined in the
consumer's `.proof/change-scope.yaml`.

The scorecard dashboard, once GitHub Pages publishing is enabled for your
repository, shows the same measurements for its latest accepted PR snapshot. Its repository
label identifies whose changes are being measured; this toolkit dashboard does
not aggregate the reference app's PRs. Older evidence without structured
measurements shows unavailable. See [report details](docs/proof/control-setup.md#reading-the-pr-size-report).

For the other controls, the [evidence results guide](docs/proof/control-setup.md#reading-scorecard-evidence)
explains **passed**, **failed**, **blocked**, and **unverified**. The dashboard
represents every trusted built-in catalog control individually, with its ID,
name, purpose, and validated effective mode and evidence status when available.
Absent rows show **Not reported**, separately from explicit `not_activated`
modes; neither means a pass. An unverified result means usable evidence is
missing, not that the check failed. The source CI run links to detailed
evidence without publishing private provider details or check URLs. The dashboard
is a published PR snapshot; its timestamp does not prove it matches the current
PR head or main. **ALLOW** means enforced controls were satisfied for that
snapshot, not that the change is ready to merge or release.

## Profiles

For opt-in real linting, fresh test reports, defensive test scenarios,
changed-code coverage, and architecture boundaries, use the
[optional quality recipes](docs/standards/optional-quality-checks.md).
Each repository chooses adoption, thresholds, and mode; these recipes add no
default required checks or branch-protection changes.
The supplied lint and architecture configurations are **TypeScript examples**.
Java and other languages need their own tools and repository-owned commands;
see [language-specific choices](docs/standards/optional-quality-checks.md#choose-tools-for-your-language).

Core is the default advisory profile: repository/documentation/ground-truth
validation, scope, PR metadata, lint, migration validation, build, unit tests,
changed-code coverage, Semgrep CE, and Gitleaks CLI. The optional additive
[GitHub profile](docs/quickstart.md#2-add-the-optional-github-profile) includes
CodeQL, Dependency Review, Secret Protection, and Dependabot verification.
Its release-attestation workflow is not PR scorecard evidence.

## Modes and providers

Keep capabilities advisory until their producer, stable check name,
exact-subject evidence, and remediation owner are verified.
[Promote one proven capability](docs/quickstart.md#8-promote-one-proven-capability);
policy mode and GitHub rulesets are separate settings. AI review remains
advisory-only. Agent-driven functional QA is an opt-in capability whose
workflow the [`qa-bootstrap` skill](skills/qa-bootstrap/SKILL.md) generates. See
[provider and control setup](docs/proof/control-setup.md).

### Bring your own Snyk and FOSSA keys

SkrillX never ships provider credentials, and this repository does not store
any. The Snyk and FOSSA workflows run only in your repository, with keys you
add yourself:

1. Create a Snyk API token and, if you want license scanning, a FOSSA API key
   in your own accounts.
2. In your repository, open **Settings > Secrets and variables > Actions** and
   add them as secrets named `SNYK_TOKEN` and `FOSSA_API_KEY`. Never commit a key
   to a file, workflow or pull request.
3. Under **Variables** on the same page, set `SNYK_CODE_ENABLED`,
   `SNYK_OPEN_SOURCE_ENABLED` and `FOSSA_ENABLED` to `true` for the scans you
   want. Set a variable to `false` to switch that scan off.

The credentialed jobs run from your default branch through `workflow_run`.
They check out a pull request's head only when it comes from the same
repository, so pull requests from forks never run next to your keys. Without
a key, the check reports `credential-missing` and is never counted as passed.
See the [Snyk](docs/providers/snyk.md) and [FOSSA](docs/providers/fossa.md)
guides for details.

## Status vocabulary

🟢 **GREEN**: authoritative pass. 🟠 **ORANGE**: advisory gap.
🔴 **RED**: enforced gap or wrong-subject evidence; blocked.
⚪ **GRAY**: inactive for this operation/subject.
Raw `not_run` or absent evidence is displayed as `no_result`, never a pass.
The default report omits inactive catalog rows; use `--all-catalog-controls`
to include them. See the [status guide](docs/proof/control-status.md).

## What runs on GitHub

Installed workflows make producers available; files alone do not prove
activation. Configure supported providers and real command variables, then
[verify a pull request](docs/quickstart.md#7-open-a-pull-request).
The collector checks the exact PR head and trusted provider provenance.
Do not make a check required until you have observed reliable results.

## Two useful badges

**Scorecard Workflow** reports workflow execution. **Latest PR Scorecard**
reports the newest accepted PR evaluation, not current `main`; workflow
success can still mean `ORANGE / ALLOW`.
[Badge setup, URLs, Pages ownership, and privacy](docs/quickstart.md#publish-the-optional-scorecard-badge)
live in the onboarding guide. Publication never changes enforcement.

## Local and pull-request flow

```text
local scan -> fix findings -> PR -> independent producers -> exact-head scorecard
```

Local results are machine feedback, not authoritative merge evidence. Follow
[workflow guidance](workflows/README.md) and [ruleset guidance](rulesets/README.md)
before requiring checks.

## Ground truth and future capabilities

Repositories own their architecture, testing, security, deployment, and
contribution docs; map existing paths in `.proof/ground-truth-ai.yaml`.
Artifact, deployment, and runtime capabilities without implemented producers
remain evidence contracts, not runnable assurances. See the
[architecture](docs/proof/architecture.md) and [producer contract](docs/proof/producer-contract.md).

## Repository map

Browse the [documentation index](docs/README.md) for adoption, operating guides,
standards, and retained design history. To run the toolkit against this repository,
use the [self-check guide](docs/self-check.md).

| Path | Purpose |
| --- | --- |
| `policies/` | Capabilities, profiles, providers, and engineering policy |
| `proof/`, `tooling/` | Evaluator, installer, producers, and validators |
| `workflows/`, `rulesets/` | GitHub workflow and enforcement templates |
| `skills/` | Reusable agent instructions |
| `pr-review/`, `prompts/`, `templates/` | Review contracts and reusable guidance |
| `security/` | Tested scanner rules and fixtures |
| `examples/` | Runnable consumers |
| `docs/proof/`, `docs/standards/` | Runtime guides and software delivery standards |
| `docs/archive/` | Historical designs and plans; current behavior is documented elsewhere |
| `.proof/`, `.github/workflows/`, `.agents/` | This repository's installed toolkit and CI |

The source and installed directories are intentional: the toolkit is also its
own consumer. See [source ownership and installed copies](docs/README.md#source-ownership-and-installed-copies)
before changing or refreshing them.

## License and validation

MIT licensed; third-party tools keep their own terms. See
[licensing](docs/licensing.md), [contributing](CONTRIBUTING.md), and the
[complete validation commands](AGENTS.md#verification).
Run `tooling/test.sh` for the repository's four unit-test suites (in parallel; `-j 1` runs them one at a time).
Read the [changelog](CHANGELOG.md) and [v1.0.0 release notes](docs/releases/v1.0.0.md)
for supported contracts, upgrade instructions, and limitations.
