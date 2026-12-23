# Agent hints

This repository holds a PHAL plugin that lists, launches, closes and checks desktop applications.
Clients send it `ovos.phal.app_launcher.*` requests on the messagebus.

## Map

| Path | Content |
|---|---|
| `ovos_phal_plugin_app_launcher/__init__.py` | The `.desktop` scan and `AppLauncherPHALPlugin` |
| `ovos_phal_plugin_app_launcher/version.py` | Version block that the release workflows write |
| `test/test_desktop_parser.py` | The parser and the filters |
| `test/test_plugin_bus.py` | The four handlers on a `FakeBus` |
| `test/test_process_race.py` | One response per request, `wmctrl` timeouts, the threshold |
| `pyproject.toml` | Dependencies and the `opm.phal` entry point |
| `README.md`, `docs/` | User documentation |

## Setup and tests

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/python -m pytest test
```

`.github/workflows/build-tests.yml` runs `pytest` on `test`.
`.github/workflows/coverage.yml` runs the same tests with coverage.
The shared workflow that `.github/workflows/lint.yml` calls runs `ruff check .`.

```bash
ruff check .
python3 docs/check_examples.py
```

No workflow runs `docs/check_examples.py`. Run it after you change the code or the pages.

## Test hazards

- On a desktop with `wmctrl`, `test_close_success_via_process` can close a real window. Run the tests on a machine without `wmctrl`.
- `test/test_desktop_parser.py` reads the application folders of the machine.
- `test/test_process_race.py` starts `/bin/true` many times.

## Rules that the tests enforce

- A request gets one response when `psutil` raises during the process scan.
- A `name` that is not a text gets one response and no exception.
- Each `wmctrl -ic` call has a timeout.
- A name below `match_threshold` must not terminate a process.

## Rules of the workflows

- The workflows write the version block in `version.py`. Do not edit it.
- A pull request title follows conventional commits. `.github/workflows/conventional-label.yml` labels it from the title.
