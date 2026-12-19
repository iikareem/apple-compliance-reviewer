# Optional CLI adapters

The packet builder runs locally. It selects one workflow and the named guides. It never starts an agent or uploads files. Removing this directory leaves the portable Skill intact.

Use a new private scratch directory outside the application. Run from the extracted package root with the virtual environment active. The example uses the historical benchmark for an offline exercise. It cannot establish current compliance.

```sh
work=$(mktemp -d)
request="$PWD/benchmarks/recorded/request.json"
python3 adapters/packet.py "$request" benchmarks/recorded/host.json --guide permissions > "$work/input.txt"
```

For a real request, run discovery and the applicable checks first. Replace both example paths. Supply a JSON object containing sanitized observations, target and snapshot, applicable findings from the diff, and current official source records with URLs, sections and dates. Explicitly identify inaccessible sources. Repeat --guide for each selected topic. For POST use the reviewed snapshot and validated PRE plan. Review the packet before using any external service. Stop if packet preparation fails.

Choose **one** command below after authorizing the selected provider to process the packet. Each command starts a new invocation in the scratch directory. These examples use the CLIs tested in the [benchmark](../benchmarks/README.md). Keep service credentials outside the packet.

### Claude Code

```sh
(cd "$work" && claude -p --no-session-persistence --tools "" --output-format text < input.txt > response.json)
```

### Codex CLI

```sh
(cd "$work" && codex exec --ephemeral --skip-git-repo-check --sandbox read-only -o response.json - < input.txt)
```

### Cursor Agent

```sh
(cd "$work" && cursor-agent -p --mode ask --output-format text "$(cat input.txt)" </dev/null > response.json)
```

Cursor may require workspace trust. Only use a trusted scratch folder. Cursor passes this text as a process argument, which can expose it to local process inspection and has a size limit. Use only short, non-sensitive packets. If a host adds narration, reject the output and request one raw JSON correction.

### Validate before use

Stop on any command failure. Run this check from the package root on the same unchanged request.

```sh
python3 skill/contracts/validate.py "$request" "$work/response.json"
```

Require VALID_PAIR and inspect the response status and verdict. Remove private scratch files after use. The commands request disabled tools, a read-only sandbox or ask mode respectively. They do not guarantee independent model memory, network isolation or provider retention policies. No adapter registers itself, alters global settings or enforces automatic review hooks.
