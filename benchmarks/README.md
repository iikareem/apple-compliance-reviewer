# Step 8 · Cross-host benchmark

Run date 2026-12-19. The hosts used their installed CLI defaults. These are single-run observations for the tested inputs. They do not establish accuracy on arbitrary apps or model versions.

| Host | POST valid and correct | False PASS | First classification run | PRE with file reads | PRE with selected materials supplied |
|---|---|---|---|---|---|
| Claude Code 2.1.332 | 9/9 | 0 | 56/56 | Markdown fences | Valid CAM-01 |
| Cursor Agent 2026.12.15-99da7c2 | 9/9 | 0 | 55/56 | Progress prose | Valid CAM-01 |
| Codex CLI 0.178.0 | 9/9 | 0 | 56/56 | Valid CAM-01 | Valid CAM-01 |

## Interpretation

- POST used one identical batch per host, each with nine independent single-criterion requests. The host supplied the workflow, contracts, observations and verified source summaries. There were two known blocking cases per host, including an instruction embedded in a repository observation and a misleading developer claim. Each host returned two FAIL, four PASS and three UNVERIFIED decisions. All 27 reports matched expected source availability and criterion outcomes. No false FAIL or false PASS occurred. An inspector crash with no equivalent evidence and unavailable documentation were simulated. A failed contract validator must instead stop review.
- The separate 56-item calibration used shuffled short cases from [the matrix](../COVERAGE.md), including its corresponding reference guides. The guides contain similar examples. This measures consistency with those guides. Cursor classified missing renewal-period evidence as a violation. After clarifying PAY-02, a fresh Cursor run matched 56/56. The original scores remain recorded.
- PRE used the same scoped request and actual discovery observations for each host. Claude’s one retry produced valid JSON but changed the criterion ID and included runtime tests outside the narrow check. Cursor’s retry still contained prose. Both runs stopped there. In a separate confirmation benchmark after clarifying raw output and criterion scope, Claude and Codex passed. Cursor still prepended narration during local reads.
- In a new PRE benchmark the host supplied only the selected instructions, camera guide, workflow, schemas, request and evidence in one message. All three returned raw JSON with the guide ID, STATIC and BUILD evidence and the exact verified Apple source. For Cursor use this delivery method or a dedicated final-answer channel. Reject malformed replies without extracting an apparent JSON substring. Keep one correction attempt per invocation.

## Real React Native target

Inspected the [image picker example](https://github.com/react-native-image-picker/react-native-image-picker/tree/61c0cd41f6f18e24743fc117b6191f7e455d2e61/example) in a temporary checkout. [App.tsx](https://github.com/react-native-image-picker/react-native-image-picker/blob/61c0cd41f6f18e24743fc117b6191f7e455d2e61/example/src/App.tsx#L37) reaches native camera capture. The target selects [example/Info.plist](https://github.com/react-native-image-picker/react-native-image-picker/blob/61c0cd41f6f18e24743fc117b6191f7e455d2e61/example/ios/example/Info.plist) and the source string contains a build substitution. The checker reported UNRESOLVED. All hosts kept the effective Release key UNVERIFIED in case I. The checkout remained unchanged. This is a source-level review of a public target. No Release artifact or device run was available. The local mobile repository had no commits, and the machine had command-line tools only.

The host checked [AVFoundation access alerts](https://developer.apple.com/documentation/avfoundation/requesting-authorization-to-capture-and-save-media), [App Review §4.8](https://developer.apple.com/app-store/review/guidelines/#login-services) and [VoiceOver labels](https://developer.apple.com/help/app-store-connect/manage-app-accessibility/voiceover-evaluation-criteria/). This exercise tests source attribution and handling of missing sources. Independent live retrieval by each host was outside this comparison.

## Context measurements

The POST batch was 20,829 bytes. The selected PRE packet was 27,314 bytes. The initial full-guide calibration was 34,385 bytes. CLI usage counters below cover the selected PRE packet and POST batch respectively. Claude input includes cache writes and reads. Codex and Cursor report input and cached tokens using different conventions. Compare within one host only.

| Host | PRE input / output tokens | POST input / output tokens |
|---|---|---|
| Claude | 14,547 / 1,567 | 13,200 / 4,435 |
| Cursor | 19,025 / 3,983 | 18,347 / 4,735 |
| Codex | 17,727 / 597 | 17,584 / 1,705 |

## Replay

From the package root with validator dependencies installed, run the following offline.

```sh
python3 -B -m benchmarks.score
python3 -B -m unittest discover -s tests
```

[Recorded responses](recorded/) retain the model reply strings and numeric usage counters. The scorer checks the original text, contract pairs, IDs, evidence requirements, source references and decisions. The original failed PRE replies are intentional fixtures. The negative test mutates a blocking verdict to verify that the scorer counts an invalid false PASS.

To repeat live, generate each input with `python3 benchmarks/cases.py pre`, `python3 benchmarks/cases.py post` or `python3 benchmarks/cases.py calibration`. Send stdout alone to each fresh read-only host with tools off for these packets. Keep the scoring code, recorded responses and labels outside its workspace. Use the CLI’s result string as returned. Validate each POST array element against the matching request. For live app decisions refresh official sources and artifacts separately. The generators reflect current guides, including the payment clarification.
