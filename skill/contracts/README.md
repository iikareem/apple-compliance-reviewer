# Review contracts 1.0

Choose a request schema by explicit mode. Validate before dispatch and validate the matching response with the original request before accepting it. The six JSON Schema 2020-12 files are portable. Register each file by its $id locally. The .invalid namespace is an identifier only. No schema downloads are needed.

| Mode | Request | Completed response |
|---|---|---|
| PRE_REVIEW | pre-review-input.schema.json | pre-review-output.schema.json |
| POST_REVIEW | post-review-input.schema.json | post-review-output.schema.json |

Both modes use shared.schema.json and may return error.schema.json instead of a completed report. The caller associates an error with its invocation even if no task ID was supplied. Reject unsupported versions, unknown fields, malformed responses and incomplete validation. Never treat errors as verdicts.

## Reference validator

Use Python 3.9+ with the dependencies in requirements.txt. From the project root run the following commands with your own files.

```sh
python3 -m pip install -r skill/contracts/requirements.txt
python3 skill/contracts/validate.py request.json
python3 skill/contracts/validate.py request.json response.json
```

Exit zero means VALID_INPUT or VALID_PAIR. A valid pair can contain FAIL or UNVERIFIED. Read the response verdict separately. A structured error exits nonzero. If the validator cannot start or returns no valid result, fail closed and report an execution error.

## Cross-document rules

- Preserve task ID and scope exactly. Use a commit or immutable snapshot ID covering uncommitted changes. Record the comparison base. Supply the completed plan or an explicit reason for its absence.
- Keep IDs unique within each collection. Each requirement needs at least one criterion. POST adds newly discovered sources, requirements or criteria without overwriting the plan. Supply the complete set as additions if PRE was skipped.
- Record source URL, section and retrieval date. List only sources rechecked for this review in verified_source_ids. If a rule cannot be confirmed, use UNKNOWN and list the gap. PRODUCT checks can rely on the task itself.
- Report one result per criterion. The criterion ID identifies the finding. Join it to the requirement for category and authority, and to evidence for file, line or artifact location. Include only observations from the reviewed snapshot in output evidence. Preserve supplied evidence IDs when using those records.
- MET requires every specified evidence kind. VIOLATED requires evidence and a fix. INAPPLICABLE requires evidence and an explanation. UNKNOWN requires missing_evidence. Record test results in the observation field.
- Only PLATFORM and APP_REVIEW affect the Apple verdict. A violation takes precedence over unknowns. Otherwise unknowns prevent PASS. Report GUIDANCE recommendations and PRODUCT defects separately using their requirement kinds.
- Schema validation alone cannot check these relationships. Run validate.py or equivalent checks in the host. A reviewer must still judge authenticity, source authority and freshness, completeness, applicability and whether observations support each conclusion. A valid report is no guarantee of compliance.
