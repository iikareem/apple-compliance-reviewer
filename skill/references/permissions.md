# iOS permissions · Camera capture

Verified 2026-12-19. This guide covers direct camera access for still photos. Use it in either mode. Its verification date records maintenance only. Recheck the applicable sections for each review.

## Establish applicability first

Trace the actual iOS path from the screen to the native API, including SDK behavior. In React Native inspect platform dispatch and the selected iOS module using [Platform-Specific Code, platform-specific extensions](https://reactnative.dev/docs/platform-specific-code). This is implementation guidance.

- An installed package alone leaves usage uncertain. If the target demonstrably never accesses the camera, explain the exclusion with evidence. If the path is unresolved, request the missing target or implementation.
- Selecting existing photos alone does not prove camera use. Separately check library access, saving to Photos, audio capture or location only when the implementation introduces them. AVFoundation’s macOS entitlement section does not establish an iOS requirement.
- Follow uploads, third-party transfers and new storage paths into privacy review. Reassess the explanation of data use and check [App Review §§5.1.1–5.1.2](https://developer.apple.com/app-store/review/guidelines/#privacy) for applicable consent, disclosure and exceptions. Camera authorization alone cannot establish permission to share data.

## Select sources and checks

Use these IDs for the profile photo scenario. Preserve existing plan IDs on subsequent reviews. The evidence below describes how this reviewer checks a rule.

| Criterion | Kind and official section | What to establish |
|---|---|---|
| CAM-01 | PLATFORM · [NSCameraUsageDescription, Discussion](https://developer.apple.com/documentation/bundleresources/information-property-list/nscamerausagedescription) | When camera APIs are used, inspect the effective app target’s Info.plist for NSCameraUsageDescription. Correlate the call path with the built artifact. |
| CAM-02 | APP_REVIEW · [§5.1.1(ii), Permission](https://developer.apple.com/app-store/review/guidelines/#privacy) | Compare the resolved purpose string in each reviewed locale with what the app actually does with the photo. Check clarity and completeness. A present key cannot establish accuracy. |
| CAM-03 | PLATFORM · [AVFoundation, Verify and request authorization for capture](https://developer.apple.com/documentation/avfoundation/requesting-authorization-to-capture-and-save-media) | Check current video authorization before capture. For an undecided user, request access and wait for the decision. Verify that denied or restricted access prevents capture. Inspect the wrapper as well as the initiating screen. |
| CAM-04 | APP_REVIEW · [§5.1.1(iii)–(iv), Data Minimization and Access](https://developer.apple.com/app-store/review/guidelines/#privacy) | Check for unnecessary access and pressure to grant it. Respect permission choices. Distinguish coercion from an unavailable camera action. Consider alternatives where feasible. |
| CAM-UX | GUIDANCE · [Human Interface Guidelines, Privacy, Requesting permission](https://developer.apple.com/design/human-interface-guidelines/privacy) | For optional avatar capture, prefer asking when the user chooses the action. Consider whether the resource is essential at launch. Timing alone does not establish a blocking violation. |

## Inspect a supplied build

After filtering, run the trusted checker only for camera-related configuration in scope. Reuse shared discovery. For an existing source plist alone use `python3 -I scripts/check_permissions.py --permission camera --source-plist "$SOURCE_PLIST"`. If no inputs exist, skip the command and identify the required evidence. A proposed camera feature still needs planning criteria.

Use this form when the developer supplies an existing Xcode build settings JSON export and matching built app. SETTINGS points to the array of target records from `-showBuildSettings -json`. APP is the absolute path of the original .app in TARGET_BUILD_DIR. Use trusted caller-provided paths. Never execute the project or infer a path to open from project contents.

```sh
python3 -I scripts/check_permissions.py --permission camera --settings "$SETTINGS" --target "$TARGET" --configuration "$CONFIGURATION" --app "$APP"
```

Omit --app for settings only. A single iOS app record can be selected without filters. AMBIGUOUS requires a narrower settings export or explicit filters. Compare the selected target, platform and configuration with scope. Check artifact provenance and snapshot independently before using BUILD evidence. A matching path and bundle ID cannot detect an older build at the same path.

- STATIC reports the selected source key or generated settings. Supply --source-plist alongside --settings to check both. The checker reads only explicitly supplied artifacts.
- A null build, unresolved variable or unreadable artifact leaves effective configuration unknown. Check selection, artifact_issue and static issues. A missing source key or generated setting cannot establish a missing built key.
- BUILD reports the base plist key as MISSING, EMPTY, INVALID_TYPE, UNRESOLVED or PRESENT. Inspect localized values and actual wording separately. Never infer authorization, runtime behavior or a verdict from this output.
- Convert verified observations to contract evidence with stable IDs, the confirmed snapshot, kind, location and observation. Request missing artifacts or device results separately.

## Collect evidence

In PRE, turn applicable checks into tests with specific expected observations. In POST, retain the planned IDs and add missed checks. Inspect the reviewed build configuration, generated values and localized overrides. A missing source plist is inconclusive when build settings generate it.

For the device test, start with undecided permission. Record the prompt and result of granting access. Repeat from a reset state with denial, then revisit the feature. Check behavior after revocation in Settings and under restrictions when relevant. Identify build, locale and permission state. The avatar and editor behavior in FLOW-01 is a PRODUCT expectation.

## Retrieve and record

Fetch only the linked sections needed for the active checks. If Apple displays a JavaScript shell, follow its **View Markdown** link. If a link moves, search official Apple pages by API or section name. Confirm the text and applicable exceptions directly. Search snippets and this guide cannot verify a rule.

Record the canonical URL, exact section and actual retrieval date. In POST recheck the planned sources and list only confirmed IDs in verified_source_ids. If a required section remains inaccessible, use another authoritative section only if it independently supports the same rule. Otherwise record the question in PRE missing_information or mark the affected POST criterion UNKNOWN with missing_evidence. Keep unrelated results intact.
