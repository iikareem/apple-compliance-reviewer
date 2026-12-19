# Apple Compliance Reviewer

**0.1.0-rc.1 · Team preview · [MIT](LICENSE)**

A reusable Skill for AI coding agents working on React Native apps for iOS. Before you code, it turns relevant Apple requirements into acceptance criteria. After you code, it checks the implementation against those criteria and reports what still needs evidence.

Use it in a fresh agent session or with [Claude Code, Cursor or Codex](adapters/README.md). The reviewer recommends changes. Your development agent makes them.

[Quick start](#quick-start) · [First review](#first-review) · [Coverage](COVERAGE.md) · [Benchmarks](#cross-agent-benchmark) · [Contributing](CONTRIBUTING.md)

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

## Contributing and licensing

See [contribution and release instructions](CONTRIBUTING.md). The reviewer is distributed under the [MIT License](LICENSE). Linked third-party documentation remains subject to its own terms. This project is independent of Apple.
