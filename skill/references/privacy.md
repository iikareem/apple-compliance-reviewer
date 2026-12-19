# iOS privacy manifests, tracking and third-party SDKs

Verified 2026-12-19. Recheck the relevant official sections and applicable exceptions at review time. Use Apple’s View Markdown link for JavaScript-only pages. Record exact source sections, URLs and retrieval dates. Treat unresolved mandatory checks as UNKNOWN in POST. In PRE include the corresponding evidence requests and tests.

## Select checks by behavior and ownership

- **PRIV-01 · PLATFORM** — For app and SDK components that collect data or access required reason APIs, trace each owner to its bundled PrivacyInfo.xcprivacy. Inspect the target resources and archive. Compare declared types, linkage, purposes and tracking against actual use. Review [Privacy manifest files, Create a privacy manifest](https://developer.apple.com/documentation/bundleresources/privacy-manifest-files) and [Describing data use in privacy manifests](https://developer.apple.com/documentation/bundleresources/describing-data-use-in-privacy-manifests). Check [TN3181, invalid tracking information](https://developer.apple.com/documentation/technotes/tn3181-debugging-invalid-privacy-manifest). Tracking declarations require tracking domains. A nonempty tracking domain list requires tracking enabled.
- **PRIV-02 · PLATFORM** — Map each required reason API call to the exact category and an approved reason covering its real use, including derived data. Verify current category lists via [Describing use of required reason API, Discussion](https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api). An SDK must declare its own use. Never rely on the app manifest to cover a dependency. Investigate any tracking use of these APIs.
- **PRIV-03 · PLATFORM** — Compare baseline and current resolved dependencies with the [SDK list and signature requirements](https://developer.apple.com/support/third-party-SDK-requirements/). Check new apps and updates adding listed SDKs, including repackaged versions. Confirm bundled manifests and, for applicable binary dependencies, request signature verification evidence. Distinguish source integration from a binary dependency. An unchanged dependency can still have required reason obligations.
- **ATT-01 · PLATFORM** — For App Tracking Transparency requests check [NSUserTrackingUsageDescription](https://developer.apple.com/documentation/bundleresources/information-property-list/nsusertrackingusagedescription) and [AdSupport, Overview](https://developer.apple.com/documentation/adsupport/). For advertising identifier access on iOS 14.5 and later verify ATT and its purpose string. Follow the [targeted permission procedure](device-permissions.md#post_review) using --permission tracking. Check the localized wording against real data flows. A plist entry alone cannot establish consent.
- **PRIV-04 · APP_REVIEW** — For cross-company advertising linkage, broker sharing or advertising identifier access check [Ask permission to track](https://developer.apple.com/support/user-privacy-and-data-use/). Inspect consent timing, purpose explanation and SDK startup. On relevant iOS versions exercise undecided, denied, granted and revoked states with a network trace. Confirm tracking only occurs with authorization. Investigate the exact exceptions for on-device linkage and fraud prevention. An analytics package alone cannot establish tracking.
- **PRIV-05 · APP_REVIEW** — Compare app and partner transfers, storage duration and purposes against [App privacy details, Data collection and Optional disclosure](https://developer.apple.com/app-store/app-privacy-details/) and [App Review §§5.1.1–5.1.2](https://developer.apple.com/app-store/review/guidelines/#privacy). Check policy, consent, retention and deletion against the implementation. Device-only processing by itself does not count as collection for the label. Check for derivatives leaving the device and evaluate all conditions before claiming optional disclosure.

## Targeted inspection

From the Skill root, pass only trusted caller-supplied paths. Omit either input when unrelated. Reuse the lockfile observations across components.

```sh
python3 -I scripts/check_privacy.py --manifest "$MANIFEST" --pod-lock "$POD_LOCK"
```

Use one manifest per owner. Treat source observations as STATIC. Use BUILD only for confirmed matching archive artifacts. The inspector checks plist shape and tracking consistency. PARSED does not verify approved values, domain accuracy, API usage, packaging or consent. Read issue_count for truncation after 20 details. CocoaPods results list up to 40 resolved names and versions from conventional PODS entries. Inspect remaining entries, Swift packages and bundled binaries manually. Missing, oversized, unparseable or unsupported inputs need further evidence. Verify the selected target actually links each relevant SDK.

## Review examples

- **Met** — The bundled tracker declares its actual tracking domains, related data and purposes. Prompt and network evidence show that tracking waits for authorization and stops after revocation.
- **Violation** — A confirmed shipped manifest declares tracking with no domains. Request corrected declarations and recheck the rebuilt archive.
- **Exclusion** — On-device analysis with no identifiable outbound transfer or broker sharing and no advertising identifier access supplies no tracking trigger on its own.
- **Unknown** — A lockfile identifies a listed SDK, but integration type and archive contents are missing. Request build provenance and packaging before assessing the signature obligation.
