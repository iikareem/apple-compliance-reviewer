# iOS typography and Dynamic Type

Verified 2026-12-19. For changed copy layouts, font wrappers, labels and inputs, recheck [Apple Typography, prioritizing important content](https://developer.apple.com/design/human-interface-guidelines/typography) and [Apple Accessibility, larger text](https://developer.apple.com/design/human-interface-guidelines/accessibility). Classify these as GUIDANCE. Use [React Native Text, allowFontScaling and maxFontSizeMultiplier](https://reactnative.dev/docs/text) for implementation details at the installed version.

## TYPE-01 · Important content stays readable and actionable

In PRE identify affected screens, localized strings and essential actions. Require STATIC inspection and a RUNTIME comparison at default and largest accessibility sizes on the smallest supported iPhone layout. Include a long translation and Bold Text if supported.

In POST run `python3 -I scripts/check_ui.py --topic typography "$FILE"` from the Skill root for selected JS or TS files. Inspect inherited limits, wrappers, line counts, fixed heights and clipping. Lexical matches may include comments or miss indirect props. Compare screenshots for the same build and locale. Check that enlarged controls remain reachable.

- Reflowing text and a reachable confirmation button meet the check.
- An essential amount cut off at large sizes needs a layout adjustment. Try wrapping or reducing fixed constraints.
- A zero maxFontSizeMultiplier removes the cap. Absence of allowFontScaling on a standard Text normally uses enabled scaling. An intentional one-line preview with reachable full text may be adequate.
- With no enlarged-size run or current guidance, return UNKNOWN for this criterion and request the missing evidence. A prop match alone establishes no failure.

For label clarity or contrast follow [accessibility](accessibility.md).
