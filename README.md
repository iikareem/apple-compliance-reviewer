# Apple Compliance Reviewer: App Store review checks for React Native iOS apps

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Version](https://img.shields.io/badge/version-0.1.0--rc.1-orange.svg)
![React Native](https://img.shields.io/badge/React%20Native-iOS-61dafb.svg)
![Agents](https://img.shields.io/badge/works%20with-Claude%20Code%20%7C%20Cursor%20%7C%20Codex-8a2be2.svg)

**Check React Native iOS features for App Store rejection risks before submission.**

Apple Compliance Reviewer is an open-source agent Skill and subagent for React Native iOS apps. Before coding, it turns the relevant [App Store Review Guidelines](https://developer.apple.com/app-store/review/guidelines/) and Apple documentation into acceptance criteria. After coding, it checks the implementation against those criteria and returns a structured PASS, FAIL or UNVERIFIED verdict.

Use it in a fresh agent session or with [Claude Code, Cursor or Codex](adapters/README.md). The reviewer recommends changes. Your development agent makes them.

[Quick start](#quick-start) · [First review](#first-review) · [Coverage](COVERAGE.md) · [Benchmarks](#cross-agent-benchmark) · [FAQ](#faq) · [Contributing](CONTRIBUTING.md)

## What it checks

Common causes of App Store rejection in React Native apps:

- **Missing permission purpose strings** in `Info.plist`, such as `NSCameraUsageDescription`, `NSMicrophoneUsageDescription`, location, photos, contacts and Bluetooth (Guideline 5.1.1)
- **Privacy manifests** (`PrivacyInfo.xcprivacy`), required reason APIs, third-party SDK manifests and App Tracking Transparency consistency (Guidelines 5.1.1 and 5.1.2)
- **Sign in with Apple** when you offer third-party login, and **in-app account deletion** (Guidelines 4.8 and 5.1.1(v))
- **In-app purchases and subscriptions**, including external payment exceptions (Guideline 3.1)
- **Accessibility**: VoiceOver labels, Dynamic Type and navigation behavior
- **Submission readiness**: demo accounts, review notes and app completeness (Guideline 2.1)

Each check requires evidence such as built artifacts, source files or test results. A library match alone is never treated as proof.

## How it works

![React Native iOS review flow from PRE_REVIEW through implementation and POST_REVIEW to PASS, FAIL or UNVERIFIED](docs/review-flow.svg)

### Visual guide

| Diagram | What it explains |
|---|---|
| [Mind map](docs/mind-map.svg) | How the developer, reviewer, contracts and evidence fit together |
| [Review workflow](docs/review-flow.svg) | Who plans, builds, verifies and resolves a finding |
| [Progressive disclosure](docs/progressive-disclosure.svg) | How a profile photo review loads only the guides it needs |
| [Reference map](docs/reference-map.svg) | Which of the nine guides and scripts apply to a feature |
| [Evidence and verdicts](docs/evidence-map.svg) | How source code, builds and device observations support a decision |

<details>
<summary>Read the workflow as text</summary>

```text
 Development agent                          Reviewer (read-only)
 -----------------                          --------------------
 1. Task: "Add a Take photo button"
        |
        |--- PRE_REVIEW request ---------->  Plan the checks
        |                                    (criteria + tests, no verdict)
        |<------------- plan --------------
        |
 2. Implement and test
        |
        |--- POST_REVIEW request --------->  Check code and evidence
        |    (snapshot + evidence + plan)    against the plan
        |<------------ verdict ------------
        |
 3. Act on the verdict
      FAIL        ->  fix the blocker, review again
      UNVERIFIED  ->  add the missing evidence, review again
      PASS        ->  done for this scope
```

</details>

`validate.py` checks every request and response. Invalid output never counts as a review.

## What a review looks like

Suppose you add a **Take photo** button to the profile editor. In `PRE_REVIEW`, the reviewer identifies the required camera purpose string and plans tests for permission approval and denial. In `POST_REVIEW`, the same feature can get three different verdicts.

| Evidence | Verdict | What to do |
|---|---|---|
| The app uses the camera and its built Info.plist lacks NSCameraUsageDescription. | **FAIL** | Fix the confirmed blocker and rebuild. |
| The key is fixed, but the only permission test is from an older build. | **UNVERIFIED** | Test the current build and provide the results. |
| All mandatory checks in scope have supporting evidence. | **PASS** | Close the scoped review and track any recommendations. |

A confirmed blocker takes precedence over missing evidence. Design guidance alone cannot cause a FAIL. A PASS cannot guarantee App Store approval. [Explore the recorded camera reviews](examples/camera/loop.md).

## Quick start

Use Python 3.9 or newer on macOS or Linux. Clone the repository beside your app and install the validator in a virtual environment.

```sh
git clone https://github.com/iikareem/apple-compliance-reviewer.git apple-compliance
cd apple-compliance
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r skill/contracts/requirements.txt
```

Check the installation with two offline examples.

```sh
python3 skill/contracts/validate.py examples/camera/pre-input.json examples/camera/pre-output.json
python3 skill/contracts/validate.py examples/camera/post-input.json examples/camera/post-output.json
```

Expect `{"validation": "VALID_PAIR"}` twice. This verifies the format and consistency of saved reports. You still need an agent to review your own app.

## First review

### 1. Prepare a request

From the reviewer repository, create a private working directory and copy the [planning example](examples/camera/pre-input.json).

```sh
work=$(mktemp -d)
cp examples/camera/pre-input.json "$work/pre.json"
echo "$work"
```

Edit `pre.json` with your task ID, description, scope, requirements and app-relative paths. Use the [PRE input schema](skill/contracts/pre-review-input.schema.json) for the required fields. Keep reports outside the app.

### 2. Ask for a plan

Start a fresh session with the reviewer repository open. Give it read-only access to the app snapshot, access to current official Apple documentation and permission to run the trusted reviewer scripts. Replace the paths in this prompt.

> Follow agents/apple-compliance-reviewer.md and skill/SKILL.md. Use /path/to/pre.json as the request and /path/to/my-app as the project root. Use the reviewer virtual environment for validation. Save only the validated JSON response to /path/to/pre-result.json. Leave the app unchanged.

If the host cannot write files, save its raw JSON response yourself. Verify the pair before handing the plan to the developer.

```sh
python3 skill/contracts/validate.py "$work/pre.json" "$work/pre-result.json"
```

### 3. Review the implementation

After implementing and testing the feature, prepare `$work/post.json` using the [POST example](examples/camera/post-input.json). Keep the same task ID and scope. Put the complete validated plan in `pre_review`. Replace all sample snapshots, changed files and evidence with your own.

Repeat the prompt in a fresh session with `post.json` and `post-result.json`. Validate the response and read its verdict.

```sh
python3 skill/contracts/validate.py "$work/post.json" "$work/post-result.json"
```

## Connect a development agent

Add this instruction to your main agent’s project instructions. Adjust the path to the reviewer folder.

> Before planning a change, follow `../apple-compliance/agents/review-loop.md` to decide whether an Apple review is needed. Recheck when scope changes. For applicable tasks, invoke the reviewer as directed and act on its validated results.

The [review loop](agents/review-loop.md) covers triggers, fixes and retry limits. The [optional CLI adapters](adapters/README.md) help hosts that accept a single review packet. No files are installed into your app automatically. The host controls permissions and session isolation.

## Coverage and limits

The reviewer covers selected permissions, privacy manifests, tracking, authentication, payments, accessibility, typography, navigation and submission readiness. See the [coverage matrix](COVERAGE.md) for specific checks and exceptions.

Both modes use [shared discovery](skill/scripts/discover_project.py) to select relevant guides and inspections. A library match is a lead. Effective build settings, device behavior and storefront eligibility need their own evidence. If a mandatory check cannot be verified, it stays open.

## Cross-agent benchmark

On December 19, 2026, all three agents returned valid JSON and the expected verdict for every POST_REVIEW case. **No agent issued a false PASS.**

| Agent | Correct POST_REVIEW decisions | Short scenarios, first run | PRE_REVIEW with selected materials |
|---|---:|---:|---|
| Claude Code | 9/9 | 56/56 | Valid JSON |
| Cursor Agent | 9/9 | 55/56 | Valid JSON |
| Codex CLI | 9/9 | 56/56 | Valid JSON |

Cursor initially treated missing subscription evidence as a violation. After the payment guide clarified when to use `UNKNOWN`, Cursor scored **56/56** on the retest.

When reading files directly, Claude initially wrapped JSON in Markdown and Cursor added narration. Supplying the selected materials in one message produced valid PRE_REVIEW responses from all three. Always validate the full response.

The benchmark used scoped scenarios, host-supplied Apple sources and a public React Native source checkout. It did not test a signed build, device behavior or independent source retrieval by each agent.

See the [full benchmark report](benchmarks/README.md) for CLI versions, token counts and limitations. Run `python3 -B -m benchmarks.score` from the package root to replay the recorded results offline.

## Build a shareable ZIP

Run `python3 tools/package.py` from the repository root. The command writes two ZIPs and a checksum file to `dist/`.

| Archive | Use it for |
|---|---|
| Team | Review workflows, agents, examples, tests, benchmark results and contribution guides |
| Skill | Standalone runtime with its license and version. Install from `contracts/requirements.txt` and start at `SKILL.md` inside the extracted folder. |

Extract each ZIP into a separate directory. To verify both archives on macOS, run `shasum -a 256 -c SHA256SUMS-0.1.0-rc.1` from the directory containing the ZIPs and checksum file.

## Troubleshooting

| Symptom | Action |
|---|---|
| Missing jsonschema or referencing | Activate your environment and reinstall the requirements from the correct archive. |
| Unknown mode or invalid input | Supply PRE_REVIEW or POST_REVIEW exactly and check the schema named in the error. |
| Narration or Markdown around JSON | Reject the response. Request one raw JSON correction. Try [selected materials](adapters/README.md) in a new run if needed. |
| No app artifact or current Apple source | Request the missing evidence. Keep unresolved mandatory checks UNVERIFIED. |
| VALID_PAIR with FAIL | Review the findings, fix confirmed blockers outside the reviewer and check a fresh snapshot. |

## FAQ

**Does a PASS guarantee App Store approval?**
No. A PASS means every mandatory check in scope has supporting evidence. App Review decisions remain Apple's.

**Does it work with Expo?**
Expo has not been tested specifically yet. The reviewer inspects the native iOS project and built artifacts, so for Expo managed apps, run a prebuild or provide the built app so that the effective `Info.plist`, entitlements and privacy manifests can be inspected.

**Which AI agents are supported?**
The Skill is plain Markdown, JSON Schema and Python, so any agent that can read files and run scripts can use it. It has been [benchmarked](#cross-agent-benchmark) on Claude Code, Cursor Agent and Codex CLI.

**Does it modify my app?**
No. The reviewer is read-only. It reports findings, and your development agent applies the fixes.

**Is this an Apple product?**
No. This is an independent community project and is not affiliated with or endorsed by Apple.

## Contributing and licensing

See [contribution and release instructions](CONTRIBUTING.md). The reviewer is distributed under the [MIT License](LICENSE). Linked third-party documentation remains subject to its own terms. This project is independent of Apple.
