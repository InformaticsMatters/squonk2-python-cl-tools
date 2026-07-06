# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

A collection of standalone Python command-line tools for administering a
Squonk2 deployment. Each file in `tools/` is an independent, executable
script (`#!/usr/bin/env python`) built on the [Squonk2 Python Client]
(`im-squonk2-client`). The tools double as worked examples for users writing
their own utilities. Most tools require Squonk2 **admin** privileges.

## Running the tools

Dependencies are managed with [uv] via `pyproject.toml` (there is no
distributable package — `[tool.uv] package = false`). Run tools with `uv run`,
which creates/updates the `.venv` from `uv.lock` automatically:

```bash
uv run tools/<tool-name>.py <environment> [args...]   # add --help for usage
```

Use `uv sync` to (re)create the environment explicitly, `uv add <pkg>` /
`uv remove <pkg>` to change dependencies (both update `uv.lock`). Commit
`uv.lock`. The pinned interpreter is in `.python-version` (3.12); the client
requires Python >= 3.11.

Every tool takes an `environment` name as its first positional argument. This
resolves against the Squonk2 client's **Environments** file (default
`~/.squonk2/environments`) — a YAML file mapping named installations to their
Keycloak/AS/DM connection variables. See the *Environment module* section of
the [Squonk2 Python Client]. `setenv-template.sh` documents the underlying
`SQUONK2_*` variables the environments file typically references; copy it to
`setenv.sh` (git-ignored) and `source` it if needed.

`./tools/list-environments.py` prints the environments available in the
current configuration and takes no arguments.

## Conventions

- **Destructive tools are gated behind `--do-it`.** Without it, a tool lists
  what it *would* do but makes no changes (e.g. `delete-test-projects`,
  `delete-old-instances`, `delete-all-instances`, `delete-instances`). Preserve
  this dry-run-by-default behaviour when adding or editing destructive tools.
- Tools use `argparse`; `--help` is always available.
- Output uses the `rich` library (`Console().log(...)`) with emoji status
  markers (`:white_check_mark:` success, `:cross_mark:`/`:boom:` failure).
- SSL warnings are silenced at import via
  `urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)`.
- No linter config or build step exists. The README advertises `black` code
  style; new code should match it. See *Testing* below for the test suite.

## Testing

A `pytest` suite lives in `tests/`, with `pytest` declared in the `dev`
dependency group in `pyproject.toml`. Run it with:

```bash
uv run pytest
```

Tests cover the pure, side-effect-free helpers within tools. Because tools are
hyphenated standalone scripts (e.g. `load-er.py`) rather than importable
modules, tests load them by path via `importlib` — see
`tests/test_load_er.py`. Extract logic into such helpers so it can be tested
without live Squonk2 API calls. GitHub Actions runs the suite on every push and
pull request (`.github/workflows/test.yaml`).

## Standard tool structure

Nearly every tool follows the same startup sequence in `main()`:

1. `Environment.load()` then `env = Environment(c_args.environment)`.
2. Set the API base URL: `DmApi.set_api_url(env.dm_api)` for Data Manager
   tools, or `AsApi.set_api_url(env.as_api)` for Account Server tools.
3. Get a token with `Auth.get_access_token(...)`. **The Keycloak client id
   differs by API**: `env.keycloak_dm_client_id` for DM, `env.keycloak_as_client_id`
   for AS. Exit non-zero if no token is returned.
4. Call the client API; results come back as an `ApiRv`/`DmApiRv`/`AsApiRv`
   with `.success` and `.msg` (a dict).

### DM API vs AS API

- **Data Manager (`squonk2.dm_api.DmApi`)** — projects, instances, jobs, job
  exchange rates. Admin-scope operations require
  `DmApi.set_admin_state(token, admin=True)`, and **deleting another user's
  instance requires impersonating its owner**:
  `DmApi.set_admin_state(token, admin=True, impersonate=owner)`. Revert with
  `admin=False` when done. See `delete-old-instances.py` for the pattern.
- **Account Server (`squonk2.as_api.AsApi`)** — organisations, units,
  products, coin charges/billing. See `create-organisations-and-units.py`.

## Data files

The checked-in `*.yaml` files (`blob.yaml`, `test.yaml`, `reference.yaml`) are
example exchange-rate datasets. Note `*.yaml` is git-ignored, so these were
force-added; new example data must likewise be force-added to be tracked.
`save-er.py` exports current job exchange rates to YAML; `load-er.py` loads
them back.

[Squonk2 Python Client]: https://github.com/InformaticsMatters/squonk2-python-client
[uv]: https://docs.astral.sh/uv
