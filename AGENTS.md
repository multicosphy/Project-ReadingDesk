# Repository instructions

<!-- BEGIN AUTO-MANAGED: repo-agents-maintainer -->

## Project purpose

ReadingDesk is a local reading queue and Markdown library. Notes link back to evidence in source material.

## Repository map

- `desk.py` implements the CLI, library layout, and note history.
- `extract.py` extracts text and source locations from local files. `zotero.py` reads tagged Zotero metadata over loopback.
- `example.py` creates the fictional demo. `tests/` contains the `unittest` suite. `docs/` contains the reader documentation.
- `skills/readingdesk-paper-reader` works from supplied text alone. Keep it independent of the CLI, unlike `skills/reading-desk`, the library companion.

## Environment and setup

Use Python 3.10 or later. The standard library is enough for the CLI and tests. Local PDF text extraction needs optional `pypdf`. Zotero is optional and requires the desktop client's Local API when enabled for a library.

## Authoritative commands

Run these from the repository root. Use a fresh path outside the repository for `demo`.

```sh
python -X utf8 -m unittest discover -s tests -v
python -X utf8 desk.py demo ../demo
python -X utf8 desk.py check ../demo
python -X utf8 package_reader.py ../paper-reader.zip
```

## Architecture and conventions

Keep `scan --dry-run`, `read`, and `check` read-only. Preserve source identity, version checks, and the previous-note link across draft and publish. Keep note sequences contiguous and protect hand edits to `Home.md` from index regeneration. Use UTF-8 for text and fixtures.

## Change boundaries

Keep real libraries, personal paths, account data, and credentials outside the repository. Use fictional fixtures. For published reading examples, cite public sources without bundling papers. The standalone ZIP includes only the reader instructions and MIT license. Do not fetch external document resources or open Zotero attachments through the CLI. Keep Zotero access on loopback, read-only, and scoped to the configured tag for top-level items.

## Verification requirements

Run the unit suite for code changes. Run the demo and `check` when changing library layout, CLI behavior, or note generation. CI runs all three commands on Windows and Ubuntu with Python 3.10 and 3.12.

## References

See the [reader guide](docs/guide.md) for the CLI workflow and the [CI workflow](.github/workflows/check.yml) for the test matrix.

<!-- END AUTO-MANAGED: repo-agents-maintainer -->
