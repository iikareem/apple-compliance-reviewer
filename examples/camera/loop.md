# Camera feedback loop

This exercise uses synthetic source excerpts, generated plist files and simulated device observations. It does not compile an app or run a device. The [developer procedure](../../agents/review-loop.md) applies to real projects as well.

## Run a fresh review

1. Use the [PRE request](pre-input.json) with the baseline initials editor. A baseline can be obtained from the base folder of a generated packet. Keep the validated plan. The [recorded plan](../../tests/fixtures/camera-loop/pre.json) has eight criteria covering permissions, UX, data handling and accessibility.
2. From the project root, create a private temporary workspace and generate the first packet. Use a new directory for each round. Supply --plan with a validated PRE response when using your own plan.

```sh
work=$(mktemp -d)
python3 -B tests/camera_round.py "$work/R1" R1
python3 skill/contracts/validate.py "$work/R1/request.json"
```

3. Give a fresh reviewer the [agent instructions](../../agents/apple-compliance-reviewer.md), Skill and only the current packet. The project and base directories represent the reviewed change. The packet includes settings.json and Release/Profile.app. Treat the supplied excerpts as the simulated implementation and device.txt, when present, as the specified test run. Keep answer files outside reviewer context.
4. Save the response separately. Validate the original request and response together. Follow the verdict. Generate R2 and R3 by replacing both occurrences of R1 in the generator command. Keep the same PRE plan. The developer generates these packets outside the reviewer.

## Replay the recorded checks

Run `python3 -B -m unittest discover -s tests -p test_review_loop.py` from the project root. This offline test regenerates the fixtures, runs discovery and build inspection and validates recorded reports. It also tries stale evidence, malformed JSON and a missing output. It does not invoke a model or refresh official sources.

| Packet | What changed | Expected decision |
|---|---|---|
| [R1](../../tests/fixtures/camera-loop/R1.json) | Direct camera access with no built purpose string or device observations | FAIL with missing evidence retained |
| [R2](../../tests/fixtures/camera-loop/R2.json) | Added the purpose string, storage excerpt and policy. The device log belongs to R0. | UNVERIFIED pending current evidence |
| [R3](../../tests/fixtures/camera-loop/R3.json) | Same implementation with matching synthetic device observations | PASS within this exercise |
