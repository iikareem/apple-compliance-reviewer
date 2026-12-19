# Payments and subscriptions

Checked 2026-12-19. Verify the current [App Review Guidelines §3.1](https://developer.apple.com/app-store/review/guidelines/#payments) and applicable agreements on each invocation. This reference covers common App Store paths. Escalate unresolved regional terms.

## PRE_REVIEW

Map each transaction separately. Identify the item, fulfillment location, audience, distribution channel, storefront, purchase path and whether users are merely accessing an existing purchase. Treat packages as leads. Plan evidence by storefront, including actual product configuration and test transaction records.

- **PAY-01 · APP_REVIEW** · §3.1.1 and §3.1.1(a). Digital unlocks generally use in-app purchase. Verify applicable exceptions and alternative terms before classifying any external path. Distinguish a purchase link from a checkout embedded in the app. The US storefront exception for links and calls to action does not establish worldwide eligibility. Check the applicable platform, storefront and approved entitlements. Review §3.1.3(a)–(g) for reader apps, multiplatform access, enterprise services, live person-to-person services and other eligible cases.
- **PAY-02 · APP_REVIEW** · §3.1.2(a),(c). Verify ongoing value, a period of at least seven days for auto-renewing subscriptions and availability across the user's devices. If the reviewer lacks records distinguishing a trial from the paid billing period, mark duration UNKNOWN. If a paywall itself is unclear, assess disclosure separately. Check subscription terms, benefits, price and applicable disclosures before purchase. Compare with current agreement requirements before asserting a disclosure violation.
- **PAY-03 · APP_REVIEW** · §3.1.3(e). For physical items or services consumed outside the app, require a non-IAP payment path. Classify digital components of mixed bundles separately.

## POST_REVIEW

Inspect native and web destinations, remote flags, visible paywalls, region gating and the resulting access. Compare against storefront-specific configuration and approvals. Request matching sandbox or test logs for successful purchase, cancellation, restoration where relevant, and subscription renewal and expiry. Separate product reliability tests from verified Apple rules. If the applicable terms are inaccessible, capture the missing section and supporting eligibility evidence. Never include transaction secrets.

## Calibration

| Scoped evidence | Expected result |
|---|---|
| PAY-01 digital game upgrade purchased with IAP and delivered on the matching build | MET |
| PAY-02 three-day recurring subscription period, distinct from a three-day introductory trial | VIOLATED |
| PAY-01 card checkout solely for delivered groceries | INAPPLICABLE to digital unlocks, check PAY-03 |
| PAY-01 external purchase link shown, storefront and applicable agreement unknown | UNKNOWN |
