# iOS reviewer coverage

Scope as of 2026-12-19. Each row represents one check within a domain. Read cells as synthetic observations for that criterion only. MET and INAPPLICABLE need supporting evidence. UNKNOWN on a mandatory rule blocks clearance. GUIDANCE findings and gaps remain visible without changing the Apple verdict.

| Criterion | Authority | MET | VIOLATED | INAPPLICABLE | UNKNOWN |
|---|---|---|---|---|---|
| [CAM-01](skill/references/permissions.md) | PLATFORM | Capture target declares its purpose | Confirmed capture without key | Initials editor only | Generated plist unavailable |
| [MIC-01](skill/references/device-permissions.md) | PLATFORM | Voice recording has built purpose key | Audio capture lacks key | Silent still photos only | Only Debug plist supplied for Release |
| [LOC-02](skill/references/device-permissions.md) | PLATFORM | Always access has both keys | Always access has only foreground key | Foreground authorization only | Native request level unclear |
| [PHO-01](skill/references/device-permissions.md) | PLATFORM | PhotoKit reads have read key | Direct reads with add-only key | Verified system picker only | Wrapper implementation missing |
| [CON-01](skill/references/device-permissions.md) | PLATFORM | Contact store access has key | Contact store access lacks key | System contact picker only | Native contact path unavailable |
| [BLE-01](skill/references/device-permissions.md) | PLATFORM | iOS 15 minimum with modern key | iOS 12 minimum without legacy key | No Bluetooth API use in target | Minimum deployment target unresolved |
| [ATT-01](skill/references/privacy.md) | PLATFORM | ATT prompt has matching purpose | ATT request lacks purpose key | No tracking or identifier access | Only source configuration |
| [PRIV-04](skill/references/privacy.md) | APP_REVIEW | Verified tracking waits for permission | Confirmed tracking after denial | Device-only analysis without sharing or tracking | No SDK network evidence |
| [AUTH-01](skill/references/authentication.md) | APP_REVIEW | Equivalent qualifying login tested | Only third-party primary login without exemption | Own first-party login only | Primary account role unknown |
| [PAY-02](skill/references/payments.md) | APP_REVIEW | Monthly renewing service with ongoing value and terms | Three-day auto-renewing billing period | One-time purchase | Trial and renewal periods indistinguishable |
| [STORE-01](skill/references/app-store-review.md) | APP_REVIEW | Complete build with working demo access | Reproducible launch crash | Local prototype outside submission scope | No submitted build |
| [A11Y-01](skill/references/accessibility.md) | GUIDANCE | VoiceOver announces and activates Save | Save announced only as button | No interactive control, only a decorative icon with no action or information | No VoiceOver run |
| [TYPE-01](skill/references/typography.md) | GUIDANCE | Large text wraps and action stays reachable | Essential amount clipped | Purely decorative illustration | Largest size untested |
| [NAV-01](skill/references/navigation.md) | GUIDANCE | Modal closes and reopens correctly | Custom header removes only exit | Back action on root screen | No dismissal test |

## Verification boundaries

- The [camera loop](examples/camera/loop.md) has independent recorded reviews. Other rows have synthetic contract scenarios and targeted inspector or manual review examples. No real-device certification is implied.
- Permission checks inspect selected keys in supplied artifacts. Privacy checks inspect manifest structure and conventional CocoaPods lockfiles. Authentication checks can inspect Apple sign-in entitlements. Verify SDK ownership, signature, target linkage and provenance separately.
- UI checks locate source signals. Verify behavior on device. Payment eligibility and submission completeness require storefront, transaction or submission evidence. No automated legal or regional eligibility decision is made.
- This selection does not cover all App Review rules, legacy OS variations, Expo configuration or every native framework. Use the linked guides for exceptions and retrieve current official sources before deciding.

Run `python3 -B -m unittest discover -s tests` from the package root. The matrix replay checks how known outcomes pass through the contracts. It cannot measure an agent’s ability to infer the right outcome from raw evidence.
