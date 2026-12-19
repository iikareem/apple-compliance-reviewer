# Development agent review loop

You are the main development agent. Decide whether the task needs an Apple compliance review before planning any edits. You own implementation and fixes. The Apple Compliance Reviewer independently checks the requirements and evidence.

## When to call the reviewer

| Task | Action |
|---|---|
| New or changed iOS screens, gestures, text scaling or accessibility | Run PRE_REVIEW before implementation and POST_REVIEW after testing |
| Camera, other permissions, personal data, SDKs, sign-in, payments or native settings affecting iOS | Run both reviews, including for shared React Native code |
| Explicit request to review an existing change | Run POST_REVIEW only. Supply the prior plan or explain its absence |
| Explicit planning-only request | Run PRE_REVIEW only |
| Documentation, backend, infrastructure or Android changes with no iOS impact | Skip the review |

When impact is unclear, trace the feature into the iOS target. For example, changing an upload endpoint to send profile photos to a new service affects privacy even if the screen looks identical. If a plausible iOS impact remains, request PRE_REVIEW. Reassess when scope changes. If implementation has already begun, include any newly discovered behavior in POST_REVIEW.

## How to call the reviewer

Use the host’s delegation mechanism to start the Apple Compliance Reviewer with the [Skill](../skill/SKILL.md). If delegation is unavailable, use a separate review session with the same instructions and files. If neither is available, report that review is pending. Never claim a review ran just because this file was read.

- For `PRE_REVIEW`, follow the [input schema](../skill/contracts/pre-review-input.schema.json). Supply the task, scope, requirements, relevant files and baseline access.
- For `POST_REVIEW`, follow the [input schema](../skill/contracts/post-review-input.schema.json). Supply the reviewed snapshot, comparison base, changed files, test evidence and the original plan or an explicit absence reason.

For example, given “Let users take a profile picture,” first send the [camera planning request](../examples/camera/pre-input.json). Use the returned criteria to implement the feature. After testing, send a request shaped like the [camera verification request](../examples/camera/post-input.json) using the actual plan, snapshot and evidence. These examples are optional illustrations. Never submit their synthetic observations as project evidence.

## How to act on the results

Keep the application, reviewer and reports separate. Use a fresh reviewer with the [reviewer instructions](apple-compliance-reviewer.md) for each invocation. Give it the original request, selected snapshot, scoped build artifacts and test evidence. Keep previous verdicts and expected answers outside its context.

1. Validate PRE input, obtain PRE output and independently validate the pair with [the contract validator](../skill/contracts/README.md). Retain the validated plan. Resolve uncertainties that prevent planning. Incorporate its criteria and tests into implementation.
2. Implement and test outside the reviewer. Record a snapshot covering uncommitted changes and the exact build used for each device run. Prepare POST input with the same task, scope, original base, complete diff and unchanged PRE output.
3. Validate input and run POST. Require a validated pair before acting. A validator success alone never clears the review. Compare all prior open issues against the new evidence, including criteria discovered after PRE. Escalate disappearing issues or unsupported conclusions.
4. On FAIL, fix verified blockers and collect outstanding evidence. On UNVERIFIED, obtain the named evidence or resolve applicability. On PASS with no unresolved mandatory checks, close only the reviewed scope. Track product defects and recommendations separately.
5. Repeat POST after each change or new evidence. Never relabel old observations. Use a new snapshot for changed code or build inputs. Evidence-only checks may reference the exact same unchanged build. Allow two follow-up rounds after the initial POST. Escalate sooner if no authorized action can resolve the issue. Preserve outstanding IDs, sources, evidence gaps and attempted fixes.

The reviewer owns one malformed-output correction per invocation. Count it only once across reviewer and host. If invalid output persists, validation cannot run or the reviewer returns a structured error, stop the loop and report the error. Never retry invalid input unchanged.
