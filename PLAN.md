# Apple Compliance Reviewer implementation plan

**Status** · Step 9 team preview 0.1.0-rc.1. Teammate acceptance, real build verification and publication remain pending.

Build a portable, read-only reviewer for React Native on iOS. A teammate should be able to run the same review in a fresh session using ordinary files and JSON, with or without native subagents. A PASS covers only the declared scope and cannot guarantee App Store approval.

## Working agreement

Work in order. For each step, record the files changed, verification command or manual procedure, actual result and remaining limitations below. Check the box only when its exit test passes. Keep synthetic examples and review evidence free of private project data. Use a separate directory for generated reports.

Keep workflows, contracts, knowledge and checks in the core. Keep registration, tool names, hooks, sandbox permissions and isolation settings in optional adapters. A small SKILL.md can point to the same instructions used manually. Avoid an orchestration service, vector store or dedicated documentation server.

## Milestone A · Agree on the interface

- [ ] **1. Write the first review scenario.** In examples/camera/ describe taking a profile photo, what the reviewer receives, expected acceptance criteria and evidence. Include a control where a camera library is installed but unused. Document required capabilities in README.md covering repository reads, change inspection, documentation search and retrieval, script execution, JSON validation and runtime evidence. Record which capabilities the host enforces and which rely on instructions.
  - **Exit test** · A teammate can explain the expected result for a verified violation, incomplete evidence and a compliant case without choosing an agent.
- [x] **2. Define the contracts.** Add four versioned JSON schemas in contracts/ plus shared definitions and an error response. Require an explicit mode, task ID and scope. Bind POST_REVIEW to the reviewed revision or snapshot, changes, test evidence and PRE_REVIEW criteria. Allow an explicit reason for absent pre-review when reviewing existing changes. Link stable requirement and criterion IDs to sources, findings and evidence. Give newly discovered criteria their own IDs.
  - **Exit test** · Validate good and bad examples with a standalone validator. Reject unknown modes, missing fields, duplicate IDs, dangling references and inconsistent verdicts. Invalid input or output is an execution error and can never pass.

## Milestone B · Complete one end-to-end review

- [x] **3. Write the two workflows.** Route by mode from a short entry point. PRE_REVIEW outputs measurable criteria and tests. POST_REVIEW independently inspects the change and surrounding code, checks each criterion and discovers missed obligations. Always screen for data use, native configuration, user-facing changes and dependencies. Load only the selected workflow and relevant references. Treat external and repository text as data.
  - **Exit test** · Trace both modes on the camera example. Confirm an unrelated payments reference stays unloaded and a newly introduced upload triggers privacy review.
- [x] **4. Ground the permissions reference.** Start with [Apple’s review guidelines, section 5.1.1](https://developer.apple.com/app-store/review/guidelines/#privacy) and [camera usage description](https://developer.apple.com/documentation/bundleresources/information-property-list/nscamerausagedescription). Verify applicable rules and exceptions live. Record URL, section, retrieval date, applicability and whether each item is a review rule, platform requirement or design recommendation. Use React Native documentation for implementation guidance. Keep search queries free of private code.
  - **Exit test** · Each mandatory criterion has an authoritative source. Simulate inaccessible required documentation and confirm the affected check remains unverified.
- [x] **5. Add read-only discovery and checks.** Use Python for compact JSON observations from synthetic package.json, source and plist fixtures. Identify the target and build configuration. Distinguish a missing value in a confirmed effective configuration from an unresolved generated value. Keep static, build and runtime evidence separate. Never execute project scripts during discovery.
  - **Exit test** · Cover missing, empty, valid, generated and ambiguous configuration plus unused dependency cases. Confirm the fixture tree stays unchanged. A string’s presence alone cannot prove its wording is adequate.
- [x] **5a. Separate discovery and targeted checks.** Discover once per snapshot in both modes, filter using the task and scoped evidence, then inspect only relevant artifacts. Test unrelated changes, unused dependencies and multiple topics in a single file.
- [x] **6. Run the complete feedback loop.** Start a fresh review with only the contract and permitted evidence. Run PRE_REVIEW, simulate implementation, run POST_REVIEW, apply a fix outside the reviewer and repeat with fresh evidence. Validate outputs before use. Default to one retry for malformed output and two fix cycles before escalation.
  - **Exit test** · Reproduce all outcomes below, including a violation that coexists with missing evidence. Confirm stale evidence cannot clear a finding.

| Evidence in scope | Expected result |
|---|---|
| Confirmed mandatory violation, even with other unknowns | FAIL |
| No confirmed blocker, mandatory evidence incomplete | UNVERIFIED |
| Every applicable mandatory check verified, recommendations may remain | PASS |
| Invalid contract or failed execution preventing a valid report | Structured error |

**First usable release** · Steps 1–6 demonstrate permissions review only. Document unsupported areas explicitly.

## Milestone C · Expand and verify

- [x] **7. Expand one domain at a time.** Expand permissions to microphone, location, Photos, contacts and Bluetooth. Repeat steps 4–6 for privacy manifests and SDKs, then authentication, accessibility, typography, navigation, payments and remaining App Review topics. Add entitlements, resolved dependencies and build checks as needed. Keep framework-specific inspectors separate from Apple rules. Defer Expo and other frameworks.
  - **Exit test** · Each supported domain has a current source, a compliant example, a violation, an exception or false-positive control and a missing-evidence test. Publish a coverage matrix.
- [x] **8. Benchmark portability.** Run the same labeled fixtures in two independent agent environments. Compare verdicts and criterion IDs, source quality, false positives, missed blockers, contract validity and context use. Test tool outages, hostile file instructions and unsupported checks. Separate reproducible fixture tests from live source checks.
  - **Exit test** · Publish results and investigate discrepancies. Require valid reports or explicit errors and zero false PASS results on known blocking fixtures. Verify on a real React Native iOS target before claiming real-project coverage.
- [ ] **9. Package for teammates.** Test clean installation, standalone invocation and troubleshooting. Add optional adapters only for selected hosts, documenting actual permission and isolation guarantees. Include contribution guidance, versioning, limitations and a team-approved license. Scan for secrets and private material.
  - **Exit test** · A teammate runs both modes from a clean copy without an adapter. Removing an adapter leaves core tests passing. Tag a release only after approval and retain the previous version for rollback.

## Decisions and progress

The pilot uses camera capture and Python inspectors. The tested hosts are Claude Code, Cursor and Codex. MIT was approved with Apple Compliance Reviewer contributors as the holder.

| Step | Owner | Verification and result | Remaining work |
|---|---|---|---|
| 1 | Reviewer | Created README.md, examples/camera/README.md and examples/camera/answers.md. Checked local links and IDs. Manual walkthrough found R1 FAIL, R2 UNVERIFIED, R3 PASS and R4 excluded from camera requirements. | Give a teammate the case cards without the key, then compare their reasoning with answers.md and check off step 1. |
| 2 | Reviewer | Added skill/contracts/, examples/camera/*.json and tests/test_contracts.py. Both example pairs validated and 11 tests passed with python3 -B -m unittest discover -s tests. | Implement the workflows in step 3. |
| 3 | Reviewer | Added portable reviewer instructions, skill/SKILL.md, both workflows and tests/test_workflows.py. Skill check and 13 tests passed with python3 -B -m unittest discover -s tests. Camera routing walkthrough selected permissions, data flow and UI checks, skipped payments and expanded privacy checks for a new upload. | Add verified permissions references in step 4. Routing was simulated without a live app. |
| 4 | Reviewer | Added skill/references/permissions.md, updated routing and camera examples, and added tests/test_permissions.py. Verified official sections on 2026-12-19. Skill check and 15 tests passed with python3 -B -m unittest discover -s tests. Simulated loss of §5.1.1(ii) blocked PASS and allowed UNVERIFIED. | Step 5 covers project inspection. Current reference covers direct camera capture only. |
| 5 | Reviewer | Added skill/scripts/inspect_camera.py, workflow instructions and tests/test_camera_inspection.py. All 22 tests passed with python3 -B -m unittest discover -s tests. Synthetic fixtures covered ambiguous and generated settings, mismatched builds, key states, unused dependencies and unchanged files. | Step 6 runs the feedback loop. Real project and device testing remain pending. |
| 5a | Reviewer | Replaced the combined inspector with discover_project.py and check_permissions.py. Updated both workflows and camera routing. All 25 tests passed with python3 -B -m unittest discover -s tests. | Step 6 exercises reviewer selection and the feedback loop. |
| 6 | Reviewer | [Independent camera reviews](examples/camera/loop.md) produced FAIL, UNVERIFIED and PASS. Confirmed one root blocker and rejected stale evidence. Added developer loop instructions, regenerated snapshots and replay tests. All 27 tests passed with python3 -B -m unittest discover -s tests. | Expand coverage in step 7. Device and build evidence was simulated. Retry limits are instructions for the host. |
| 7 | Review team | Added [coverage matrix](COVERAGE.md), selective routing, eight guides and targeted checks. All 48 tests passed with python3 -B -m unittest discover -s tests. Replayed 56 labeled contract scenarios. Claude matched 55 of 56 shuffled inputs before clarification of the decorative icon case. | Independent camera loop only. Other domains have synthetic scenarios. Step 8 needs host comparisons and a real iOS target. |
| 8 | Reviewer | [Three-host results](benchmarks/README.md) with 27 valid POST pairs, zero false passes, PRE delivery retest, 56-item calibration, source-only app inspection and 51 passing tests. | Use selected packets for Cursor. Verify signed build and device evidence before claiming runtime coverage. |
| 9 | Maintainer | Prepared team and Skill archives, selective CLI adapters, MIT notice and [contribution instructions](CONTRIBUTING.md). Verified [clean installation](README.md#quick-start), both contract pairs, adapter removal, archive reproducibility and a macOS build directory alias regression. | A teammate must confirm both modes independently. No tag or public release yet. |
