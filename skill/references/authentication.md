# Authentication and account lifecycle

Checked 2026-12-19. Fetch the sections linked to the relevant flows again for each review. Keep provider credentials and personal data out of reports.

## PRE_REVIEW

Establish who owns the account, whether it is created automatically, the identity providers and what each unlocks. Define separate criteria for each applicable flow.

- **AUTH-01 · APP_REVIEW** · [§4.8 Login Services](https://developer.apple.com/app-store/review/guidelines/#login-services). For third-party or social sign-in to a primary app account, require an equivalent alternative that limits collection to name and email, supports a private email and avoids advertising use of interaction data without consent. Sign in with Apple is one possible choice. Check exclusions for first-party-only sign-in, qualifying school or enterprise logins, specific service clients, supported civic identity systems and alternative marketplaces. Document precisely why an exclusion applies.
- **AUTH-02 · APP_REVIEW** · [§5.1.1(v)](https://developer.apple.com/app-store/review/guidelines/#privacy) and [Apple's deletion guidance](https://developer.apple.com/help/app-review/guideline-reference/5-1-1-account-deletion). Check whether login is justified by significant account features. Where creation is supported, including automatic accounts, let users initiate deletion in-app. A direct link to complete deletion on the web can qualify. Check identity confirmation, completion, retained data and any regulated-industry exception. For social credentials review revocation and disconnection. For Apple sign-in check token revocation guidance. Follow active subscriptions into payments review.
- **AUTH-03 · PLATFORM** · For native Apple sign-in verify the [entitlement, Discussion](https://developer.apple.com/documentation/bundleresources/entitlements/com.apple.developer.applesignin). Request the effective signed target's export and native login test. Skip this criterion for unrelated OAuth implementations.

## POST_REVIEW

Trace the iOS screen through provider configuration, server behavior and success, cancellation and returning-user tests. Compare primary-account access across providers. For deletion, examine sanitized end-to-end observations, including the resulting account and associated data state. A button alone cannot establish completion.

From the Skill root, run `python3 -I scripts/check_entitlements.py "$ENTITLEMENTS"` on the selected source plist. Add `--signed` only for a verified entitlements plist exported from the matching signed artifact. Independently establish target, version, configuration and snapshot. The script reports structure only. Compare unfamiliar values with the current Xcode capability. An absent source key alone leaves the signed capability unresolved.

## Calibration

| Scoped evidence | Expected result |
|---|---|
| AUTH-02 deletion starts in the app’s own settings and verified direct web completion removes the account and associated data | MET |
| AUTH-02 ordinary consumer accounts can be created but deletion is only available through an unlinked website | VIOLATED |
| AUTH-01 only Google sign-in authenticates a consumer primary account and no exclusion applies | VIOLATED |
| AUTH-01 dedicated mail client requires the service login only to read that service’s mail | INAPPLICABLE if the service-client exclusion is verified |
| AUTH-03 source entitlement present, signed export unavailable | UNKNOWN |
