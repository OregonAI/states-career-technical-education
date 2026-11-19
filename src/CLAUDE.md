# src: this domain's ingester and checks

- **Test first.** Write the failing test in `tests/`, watch it fail, then write the code. Tests fake the
  network. The `unit-tests` job in `.github/workflows/ci.yml` already runs them.
- **Use the toolkit's primitives:** `Fetcher` for fetching, `record_snapshot` for snapshots and hashes,
  `write_document` for documents. `ingest.py` shows the shared flow.
- **One module per state: `src/states/<state>.py`**, found by name (no registry to edit). It defines only the
  hooks the state needs (the contract is in `src/states/__init__.py`). It imports from `ingest_common` and
  `ingest_docx`, never from another state or `ingest.py`; cleanup two states need moves to
  `ingest_common.py`. PDFs and Word files are shared; there is no OCR yet, so a scanned PDF is a stub.
- **Fetch honestly:** the toolkit's User-Agent and per-host rate limit, as shipped, through
  `ingest.make_fetcher`. A refusal or bot challenge is an error to report, and the entry becomes a stub. The
  curl-on-challenge fallback stays off (Corpus rule 9) until the owner decides otherwise.
- **Per-source cleanup lives in the state's `to_text` hook**, one function per source format, each with a
  test built from a real snapshot in `tests/<state>/` (fixtures in `tests/fixtures/<state>/`; tests of the
  shared flow stay in `tests/`). `tests/seedutil.py` writes a temp seed directory.
- **Every generated file has a `--check` mode** and a step in both `scripts/gates.sh` and the `generated`
  job in `ci.yml` (`tests/test_gates_parity.py` fails if they differ), and is rebuilt by `scripts/regen.sh`.
- **A check must be able to fail.** Prove it by running it once against a broken input, and keep that
  proof as a test.
- **Pin every dependency exactly** in `requirements.txt`, with the reason.
- **Shared tests do not pin today's counts.** A state's PR adds files only (CLAUDE.md, Workflow).
- Search, filters, `compare` and `coverage` are toolkit features: build them in `OregonAI/corpus-toolkit`
  and move this repo's pin.
