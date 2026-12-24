# Agent notes

This package is one OpenVoiceOS MediaProvider plugin. It searches radio-browser.info through
`pyradios` and returns `mediavocab.Release` objects.

## Map

| Path | Content |
|---|---|
| `ovos_media_provider_pyradios/__init__.py` | `PyRadiosMediaProvider`, `station_to_release`, ranking |
| `ovos_media_provider_pyradios/locale/<lang>/pyradios.voc` | Service name words that the search removes |
| `ovos_media_provider_pyradios/version.py` | Version. The release workflow writes it: do not edit it. |
| `pyproject.toml` | Metadata, dependency floors, entry point `opm.media.provider` |
| `test/` | Tests with a mock radio-browser client |
| `docs/` | Pages, and `check_examples.py` |

## Setup and tests

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest test/ -v
```

`.github/workflows/build_tests.yml` and `coverage.yml` run the tests in `test/` with the `test`
extra.

## Lint

```bash
ruff check .
```

`.github/workflows/lint.yml` runs the shared ruff workflow of `OpenVoiceOS/gh-automations`.

## Docs check

```bash
python3 docs/check_examples.py
```

Run it after a change of the code, the locale files or the pages.

## Rules that the tests enforce

- `SERVED_MEDIA` is `{MediaType.RADIO}`, and a music request gets no result.
- The service name is not part of the searched station name.
- A title that holds only the service name, in a request without genres, starts no search.
- A station with the asked name has the confidence 0.95 and ranks first.
- A station without a name or a URL is skipped, and a backend error gives an empty list.
- The dependency floors exclude releases of `ovos-plugin-manager`, `mediavocab` and `pyradios`
  that do not work (`test/test_dependency_floors.py`).
- `ovos-utils` is a declared dependency.

## Release

`.github/workflows/release_workflow.yml` publishes an alpha to PyPI when a pull request is
merged into `dev`. A pull request that changes only documentation makes no alpha.
Documentation is the README, a Markdown page or an image in `docs/`, and a root `.md` file that
is not a changelog, a license or a notice. A `.py` file in `docs/` is not documentation.
