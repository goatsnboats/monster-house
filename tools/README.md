# tools/ — project tools (not shipped to the house)

- `reqs/`: the requirements traceability checker (ADR 0001). It checks
  `docs/requirements/`, `docs/architecture/components.yaml` and `docs/interfaces/`, and
  regenerates `docs/requirements/trace.md`.
- `voice/`: a theme's voice clips: Piper stand-ins, phone recordings converted to the
  theme's audio format, and a check that every clip has its line and file
  ([README](voice/README.md)).
- `results/`: the scripts that make each build step's evidence in `docs/results/`.

## How to run it

From the repository root:

```bash
.venv/bin/python -m tools.reqs.check              # check, and regenerate trace.md
.venv/bin/python -m tools.reqs.check --no-write   # check only
.venv/bin/python -m tools.reqs.check --strict     # gaps and warnings fail too
.venv/bin/python -m tools.reqs.check --impact SYS-004
.venv/bin/python -m pytest tests/test_reqs_check.py
```

What it checks and what the fields mean: `docs/requirements/README.md`.

| File | Does |
|---|---|
| `reqs/check.py` | Command line: runs the checks, prints findings, writes `trace.md`, the pages and `shared/messages/` |
| `reqs/load.py` | Reads the files into plain data |
| `reqs/checks.py` | The checks (errors, gaps, warnings); ICD examples are checked with `shared/schema.py` |
| `reqs/gen_messages.py` | Writes the message classes in `shared/messages/` from the ICDs (ADR 0003) |
| `reqs/shared_topics.py` | Compares ICD topics with `shared/topics.py` |
| `reqs/budget.py` | Adds up what components need against what their hosts provide, per stage |
| `reqs/trace.py` | Writes `trace.md` |

It grew from the TS-001 trial script (`trials/ts-001/a/check.py`), which stays as it was.
