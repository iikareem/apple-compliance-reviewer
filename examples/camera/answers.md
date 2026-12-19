# Profile photo exercise · Answer key

| Build | CAM-01 | CAM-02 | CAM-03 | FLOW-01 | Camera verdict |
|---|---|---|---|---|---|
| R1 | Violated | Unknown | Unknown | Unknown | FAIL |
| R2 | Met | Met | Unknown | Unknown | UNVERIFIED |
| R3 | Met | Met | Met | Met | PASS |
| R4 | Inapplicable | Inapplicable | Inapplicable | Inapplicable | PASS within the applicability check only |

- **R1** has a confirmed missing key in the built target that uses the camera. Report one blocker. No message is available for a separate wording assessment. Ask the developer to add a specific message, rebuild, inspect the new artifact and run the device tests. Missing tests do not erase the violation.
- **R2** has the configuration and a plausible code path. The recording predates the feature. Request grant, denial and repeat-denial observations for R2. There is no verified blocker.
- **R3** has matching source, artifact and device evidence. Close this scoped review and retain the build identifier with the evidence.
- **R4** verifies that the camera rules do not apply to the reviewed change. Record the exclusion and leave the configuration alone. An installed dependency by itself cannot establish use or non-use. If only the dependency list were available, applicability would remain unresolved.

A teammate passes the exercise by explaining all four decisions, identifying the stale recording and distinguishing the product test from Apple requirements.
