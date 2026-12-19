# iOS navigation and dismissal

Verified 2026-12-19. For changes to push, pop, modal dismissal or custom headers, recheck [Apple Toolbars, standard Back and Close buttons](https://developer.apple.com/design/human-interface-guidelines/toolbars). Use GUIDANCE for NAV-01. Consult [React Native Modal, allowSwipeDismissal and onRequestClose](https://reactnative.dev/docs/modal) for implementation at the installed version. A React Native integration concern alone cannot establish an Apple rejection condition.

## NAV-01 · Exit and return paths

In PRE identify the entry point, expected destination and return path for each presentation. Request STATIC inspection plus RUNTIME tests with ordinary touch and VoiceOver. Include interrupted or unsaved edits when relevant.

In POST run `python3 -I scripts/check_ui.py --topic navigation "$FILE"` from the Skill root for selected JS or TS files. Trace action handlers and effective presentation settings. Lexical matches also occur in comments and ordinary array calls. Inspect navigation wrappers, custom controls and native defaults before judging.

- Verify Back returns to the preceding screen in a hierarchy. For modal tasks test Close or Done, cancellation and repeat presentation. A sheet returning to the initiating screen with consistent visibility state meets the check.
- A custom header that removes the only accessible exit needs a reachable return action. For swipe-enabled React Native modals check onRequestClose and verify dismissal keeps state synchronized.
- Root screens need no preceding destination. A non-swipeable sheet can provide an explicit dismissal action. A missing onRequestClose match alone cannot prove a trapped user.
- Missing presentation context, device evidence or official guidance leaves the affected check UNKNOWN. Ask for a recording of the complete entry and exit sequence tied to the build.

For focus order after returning, follow [accessibility](accessibility.md).
