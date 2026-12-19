# iOS permission selection

Checked 2026-12-19. Fetch the applicable official section again in each invocation. These PLATFORM checks concern the effective target. Use the camera guide separately for camera capture. Check only the paths actually used by the iOS implementation, including native SDK behavior.

## PRE_REVIEW

Trace the intended action to its native API and choose the narrowest applicable row. Retain distinct IDs for each permission. Define tests for grant, denial, revocation and narrower access if supported. For each required prompt add a separate APP_REVIEW check for an accurate localized explanation, data minimization and respect for refusal under [§5.1.1(ii)–(iv)](https://developer.apple.com/app-store/review/guidelines/#privacy). Follow data sharing into privacy review.

| ID and checker argument | When to check | Official section and expected configuration |
|---|---|---|
| MIC-01 · microphone | Audio capture including a video track with microphone input | [AVFoundation, Configure access alerts](https://developer.apple.com/documentation/avfoundation/requesting-authorization-to-capture-and-save-media) requires NSMicrophoneUsageDescription. Playback or a silent photo alone does not demonstrate recording. |
| LOC-01 · location | When In Use authorization | [Core Location, Provide descriptions](https://developer.apple.com/documentation/corelocation/requesting-authorization-to-use-location-services) requires NSLocationWhenInUseUsageDescription. |
| LOC-02 · location-always | Always authorization | Check both the When In Use key and NSLocationAlwaysAndWhenInUseUsageDescription per the same Core Location table. Trace the actual authorization request. A location package alone cannot establish this level. Recheck version-specific requirements for legacy iOS. |
| PHO-01 · photos | Direct PhotoKit library read or read/write | [NSPhotoLibraryUsageDescription, Discussion](https://developer.apple.com/documentation/bundleresources/information-property-list/nsphotolibraryusagedescription). Verify limited access separately. A [system picker](https://developer.apple.com/documentation/photosui/phpickerviewcontroller) alone can supply user selections without library authorization. Check for later asset fetches. |
| PHO-02 · photos-add | Add-only library APIs | [NSPhotoLibraryAddUsageDescription, Discussion](https://developer.apple.com/documentation/bundleresources/information-property-list/nsphotolibraryaddusagedescription). Distinguish app-private storage from saving to Photos. |
| CON-01 · contacts | Direct access to the contact store | [NSContactsUsageDescription, Discussion](https://developer.apple.com/documentation/bundleresources/information-property-list/nscontactsusagedescription). [CNContactPickerViewController, Overview](https://developer.apple.com/documentation/contactsui/cncontactpickerviewcontroller) can return selections without store access. |
| BLE-01 · bluetooth | Device Bluetooth interface access | [NSBluetoothAlwaysUsageDescription, Discussion](https://developer.apple.com/documentation/bundleresources/information-property-list/nsbluetoothalwaysusagedescription). For deployment targets earlier than iOS 13 also check [NSBluetoothPeripheralUsageDescription](https://developer.apple.com/documentation/bundleresources/information-property-list/nsbluetoothperipheralusagedescription). Verify the deployment target independently of the test device OS. |

## POST_REVIEW

Compare actual API calls with the planned authorization level. Use an explicit argument from the table and trusted artifact paths. For a supplied Xcode settings export and original built app run the following from the Skill root.

```sh
python3 -I scripts/check_permissions.py --permission "$PERMISSION" --settings "$SETTINGS" --target "$TARGET" --configuration "$CONFIGURATION" --app "$APP"
```

For source-only checks use --source-plist with the selected file instead of build arguments. Inspect generated overrides and confirm the reviewed snapshot, target and locale. A source key alone leaves the effective build unverified. For Always location inspect both returned keys. For Bluetooth resolve UNKNOWN legacy_scope before clearing the check. A confirmed missing required key in the matching built app with demonstrated use is a violation. An unresolved variable or unmatched build requires more evidence.

Check purpose text and actual device outcomes separately. Verify that declining or revoking one permission protects the resource, that narrower access is respected and that the app handles the decision. If an official rule, API path or test result remains unavailable, keep affected mandatory checks UNKNOWN. Never infer consent from key presence.
