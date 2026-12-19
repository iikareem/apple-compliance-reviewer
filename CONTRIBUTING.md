# Contributing

Start with the [coverage matrix](COVERAGE.md). Describe the behavior, relevant iOS versions, expected result and how to reproduce it with synthetic data. Do not submit credentials, private app files, personal data, captured user sessions or signed builds. Report sensitive findings privately to the project maintainers.

## Change one behavior at a time

1. Cite the applicable official section and record the retrieval date. Document exceptions and distinguish platform obligations, App Review requirements, design guidance and product expectations.
2. Update the guide and selective routing. Keep host-specific code in adapters. Inspect only caller-selected inputs. Never execute scripts from the app being reviewed.
3. Test compliant, violated, excluded and unknown cases. For regressions, include a failing case and show how the change fixes it. Preserve criterion IDs. Explain any changes to captured benchmark inputs or expected results.
4. Follow the [installation guide](README.md#quick-start), then run the offline checks below. Include results and limitations with your change.

```sh
python3 -B -m unittest discover -s tests
python3 -B -m benchmarks.score
python3 tools/package.py
```

## Release checklist

The package version in VERSION is separate from the JSON contract version. Increment the patch for compatible fixes, minor for added capabilities and major for breaking changes. Use an rc suffix for a preview. Document schema migrations separately.

Inspect changes to tools/files.txt before adding any new file to a release. Verify both ZIPs in a fresh temporary directory. Check the checksums, create a clean environment, validate both modes, replay tests without adapters and inspect the archive contents for secrets. The automated pattern scan is limited. Have a teammate run the quick start and report their results before a public release.

Keep the previous archive and checksum. Install upgrades side by side in separate directories. To roll back, restore the previous package path and virtual environment in host instructions and validate the matching contract version. Tag and publish only with explicit approval.

Submit only material you have the right to share under the [MIT License](LICENSE).
