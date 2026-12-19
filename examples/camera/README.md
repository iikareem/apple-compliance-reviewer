# Exercise · Profile photo capture

Give this page to the reviewer first. All observations are synthetic. Assume the Apple sources below have been verified for the exercise. A live review must independently confirm them. These cards exercise a subset of the [camera checks](../../skill/references/permissions.md). Assess additional requirements such as coercion and minimization separately in a live review.

## PRE_REVIEW · Task PHOTO-01

A user taps **Take photo** in Edit Profile, takes a still photo and confirms it as their local avatar. They can decline access and continue editing without changing the avatar. The existing screen supports initials. The proposed feature uses the device camera directly. It does not record audio, save to Photos or upload data.

Review camera access in the React Native iOS app target Profile, Release configuration, English locale. The developer provides the story above, a baseline snapshot R0 showing the existing editor, and the planned native camera integration. No implementation evidence is expected yet.

### Expected planning result

| ID | Acceptance criterion | Evidence to request |
|---|---|---|
| CAM-01 | The target that accesses the camera includes NSCameraUsageDescription in its effective Info.plist | Trace the action to native camera use and inspect the built app’s plist for that target |
| CAM-02 | The user-facing message accurately explains why the camera is used | Compare the resolved English text with the actual photo and data flow |
| CAM-03 | Capture proceeds only with authorization | Inspect the permission branch and device observations for first use, grant and denial |
| FLOW-01 | Grant and confirmation update the avatar. Denial preserves it and leaves the editor usable | Separate device runs starting with permission undecided, plus a return visit after denial |

CAM-01 follows [the camera key documentation](https://developer.apple.com/documentation/bundleresources/information-property-list/nscamerausagedescription). CAM-03 follows [Apple’s capture authorization guidance](https://developer.apple.com/documentation/avfoundation/requesting-authorization-to-capture-and-save-media). CAM-02 follows [App Review Guidelines §5.1.1(ii)](https://developer.apple.com/app-store/review/guidelines/#privacy). FLOW-01 is a product test. Report it separately from the Apple verdict. The device runs are the evidence standard chosen for this exercise.

If the implementation adds uploads, microphone use or library access, expand the review before deciding. Do not assume those requirements apply to every camera feature.

## POST_REVIEW · Independent case cards

For each case, use the task, criteria and observations below. Identify each criterion as met, violated, unknown or inapplicable. Give one scoped verdict, the decisive evidence and the next action. Each case is independent.

**A · Build R1.** The diff connects Take photo to a native camera session. The permission branch waits for authorization. The built Profile Release app’s Info.plist has no NSCameraUsageDescription. There are no device runs.

**B · Build R2.** The same integration waits for authorization and returns to the editor on denial. The built app’s effective English message reads “Use the camera to take a photo for your profile.” The only device recording is from R0.

**C · Build R3.** The source and built message match B, independently checked on R3. An iPhone test on R3 shows the stated prompt after Take photo. Grant allows capture and confirmation updates the avatar. A separate fresh permission run shows denial starts no capture, preserves the avatar and leaves editing usable. Reopening the action while denied starts no capture.

**D · Build R4, dependency control.** A separate task, PHOTO-02, changes only the initials editor. The camera package is installed. The full reviewed target and native initialization show no camera access, automatic startup or reachable camera action. The built app has no camera purpose string. Scope is limited to whether this change triggers the camera checks.

Compare with the [answer key](answers.md) after recording your decisions.
