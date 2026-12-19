# iOS accessibility

Verified 2026-12-19. Recheck the relevant Apple sections each review. Use GUIDANCE for these HIG checks. HIG concerns alone cannot block an Apple verdict.

## Scope and sources

For changes to visible controls, grouping, focus, colors or assistive interactions, use [Apple VoiceOver, labels and grouping](https://developer.apple.com/design/human-interface-guidelines/voiceover) and [Apple Accessibility, contrast and color](https://developer.apple.com/design/human-interface-guidelines/accessibility). Check [React Native Accessibility, accessibilityLabel and accessibilityRole](https://reactnative.dev/docs/accessibility) for implementation details at the installed version.

## Checks

In PRE select affected criteria and test states. In POST inspect the actual iOS component tree, then verify on the reviewed build. Run `python3 -I scripts/check_ui.py --topic accessibility "$FILE"` from the Skill root for selected JS or TS files. This lexical filter can match comments or miss wrapper props. Trace each match. Keep STATIC and RUNTIME evidence separate.

- **A11Y-01** · With VoiceOver, traverse the changed flow in order and activate controls. Verify names, roles, state changes and recovery after dismissal. A Save button announced and activated as intended meets the check. An icon announced only as “button” needs a meaningful localized name. Verify nested text and accessible parent grouping before suggesting an explicit label. For the control naming check, mark a purely decorative icon with no action or information INAPPLICABLE. If it is inside a button, assess the parent button’s name separately.
- **A11Y-02** · Compare foreground and background colors for each state in light and dark appearances. Check Increase Contrast and ensure errors remain identifiable without hue. Record screenshots, measured contrast and the applicable benchmark from the current Apple section. An error identified only by red text color needs another cue.

If device evidence or the relevant Apple section is unavailable, use UNKNOWN for that check and request the specific run or section. For enlarged text follow [typography](typography.md). For changed presentation follow [navigation](navigation.md).
