# Submission readiness

Checked 2026-12-19. Recheck [App Review Guidelines §2.1 App Completeness](https://developer.apple.com/app-store/review/guidelines/#app-completeness) and Before You Submit. Scope covers completeness and reviewer access. This check alone cannot certify an entire submission.

## PRE_REVIEW

Load for submission reviews or when a change affects reviewer access, essential links, demo data, services or product visibility. A development placeholder outside the distributed target is insufficient evidence of a submission defect.

- **STORE-01 · APP_REVIEW** · §2.1(a). Require a working submission with reachable services, final content, usable URLs and access to gated features. Identify required hardware and supporting review information. Where legal or security obligations prevent a demo account, verify Apple's prior approval for a fully functional built-in demo mode.
- **STORE-02 · APP_REVIEW** · §2.1(b). Plan access to configured in-app purchases and accurate reviewer notes for any unavailable items. Cross-check the payments reference for the transaction rules themselves.

## POST_REVIEW

Match the submitted build, environment and metadata version. Trace a clean launch through changed flows on device. Check for reproducible crashes, placeholder content, broken links, unavailable services or gates that prevent review. Request sanitized test observations and review-note evidence without credentials. For purchases, compare the configured catalog with items reviewers can reach and explanations for discrepancies. Reproduce suspected outages before attributing them to the app.

## Calibration

| Scoped evidence | Expected result |
|---|---|
| STORE-01 submitted build tested with a working demo account, complete flows and reachable links | MET |
| STORE-01 reproducible launch crash on a supported device in the submission build | VIOLATED |
| STORE-02 submitted app has no configured products, purchase surfaces or digital unlock paths | INAPPLICABLE |
| STORE-01 demo-mode exception asserted, prior approval evidence unavailable | UNKNOWN |
