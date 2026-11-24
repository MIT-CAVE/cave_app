---
name: start-app
description: Convert a newly initialized CAVE app from the bundled example selector to a custom app in cave_api/src/app.py, including migrating or integrating user-provided scripts, inferring dependencies, and wiring up the initial CAVE UI. Use when starting a new custom app, switching away from the examples framework, or porting an existing Python script or model into CAVE.
---

# Starting a New Custom CAVE App

A freshly initialized CAVE app ships with `cave_api/api.py` configured to **Option 1** (the interactive example selector). Use this workflow to switch the entry point to **Option 2** (`cave_api/src/app.py`) and build out a custom app — either from scratch or by adapting one or more scripts provided by the user.

> [!IMPORTANT]
> Keep `cave_api/examples/` intact as a read-only reference library. All custom app code goes in `cave_api/src/` and static data files go in `cave_api/data/`.

---

## 1. Understand Requirements & Inspect User-Provided Scripts

Before editing code, gather what the new app needs to do. If the user provides an existing Python script, set of scripts, notebook, or data files, inspect them carefully and infer:

1. **Core logic & entry points**:
   - Identify the model, simulation, optimization, or data pipeline functions, their inputs, and their outputs.
   - Separate pure computation/model logic (which belongs in helper modules under `cave_api/src/`) from CAVE UI/session formatting (in `cave_api/src/app.py`).
2. **Python dependencies**:
   - Scan imports across all provided scripts.
   - Classify each import as standard library, already-installed package (check `pyproject.toml`), local sibling module (to move into `cave_api/src/`), or missing third-party PyPI package.
   - Do **not** add missing packages automatically — follow [add-dependencies](../add-dependencies/SKILL.md) and ask the user first.
3. **Static data files**:
   - Identify any CSV, JSON, GeoJSON, Excel, or other files loaded from local paths. Plan to place them in `cave_api/data/` and load them with `importlib.resources` (never hardcoded host paths).
4. **Interactive UI mapping**:
   - Map user-tunable parameters to CAVE `panes` (`props` + `values` + `layout`).
   - Map outputs to the appropriate `session_data` keys: `maps` / `mapFeatures` (nodes, arcs, geos), `groupedOutputs` (charts/tables), `globalOutputs` (KPIs), `pages`, or `socket.export()` / `socket.notify()`.
   - Decide what runs on `"init"` vs. what should be triggered explicitly via a button or control `apiCommand` (especially for expensive or slow computations).

### When You Hit a Snag — Ask the User

Do not silently guess, drop functionality, or fabricate data when requirements are unclear. Stop and ask concise, targeted questions whenever you encounter:

- **Unknown, internal, or missing imports** (e.g. a local module that wasn't provided, or an import whose PyPI package name is ambiguous).
- **Missing data files or unclear schemas** (e.g. a script reads `input.csv` that isn't in the workspace).
- **External dependencies or secrets** (API keys, database credentials, URLs, or services not configured in `.env`).
- **Non-web patterns that need translation** (e.g. `input()` prompts, `matplotlib.pyplot.show()`, or writing output files to disk — confirm how the user wants those represented in CAVE).
- **Ambiguous UX / product choices** (which script parameters should be exposed as controls, default values/ranges, or how results should be visualized — map vs. charts vs. KPIs).
   - Note: Don't be overly bothersome about every single parameter. Focus on the ones that are user-facing or that affect the app's behavior.

---

## 2. Add Any Required Python Dependencies

If the new app or ported scripts need third-party packages not already in `pyproject.toml`:

1. Follow the [add-dependencies](../add-dependencies/SKILL.md) skill.
2. Present the inferred packages and get **explicit user confirmation** before editing `pyproject.toml` under `[project.optional-dependencies]` → `api`.
3. Note that `cave run` and the task runner (`cave task reset`, with user confirmation) must be rebuilt after updating `pyproject.toml`.

---

## 3. Switch `cave_api/api.py` to Option 2 (`cave_api/src/app.py`)

Update `cave_api/api.py` to comment out Option 1 (the example selector) and uncomment Option 2:

```python
# ── Option 1 (default): Browse all examples via the example selector ──────────
# from cave_api.examples.selector.example_selector import execute_command

# ── Option 2: Start your own app ──────────────────────────────────────────────
from cave_api.src.app import execute_command
```

Keep `cave_api/api.py` as a thin router into `cave_api/src/app.py`. Leave `cave_api/examples/` untouched.

---

## 4. Structure Custom Code and Data

Organize the app cleanly inside `cave_api/`:

- **`cave_api/src/app.py`**: Defines `execute_command(session_data, socket, command="init", **kwargs)` and routes `"init"`, `"reset"`, and custom `apiCommand` strings.
- **`cave_api/src/<module>.py`**: Place ported scripts, model logic, or helper builders alongside `app.py` (e.g. `cave_api/src/model.py`, `cave_api/src/data_loader.py`) and import them via full package paths (`from cave_api.src.model import run_model`).
- **`cave_api/data/`**: Store static data files here and load them with `importlib.resources` (see `cave_api/examples/data_local_example.py`):

```python
import json
from importlib import resources

data_folder = resources.files("cave_api.data")
with open(data_folder.joinpath("my_data.json").__str__()) as f:
    data = json.load(f)
```

> [!NOTE]
> Python file edits in `cave_api/src/` hot-reload automatically while `cave run` is active. Adding or editing files in `cave_api/data/` or `pyproject.toml` requires restarting `cave run`.

---

## 5. Build Out `cave_api/src/app.py`

Start from the minimal template in `cave_api/src/app.py` and build an initial working vertical slice before layering on extra features:

1. **Consult the API schema**: Use [api-reference](../api-reference/SKILL.md) for the `execute_command` signature, the 10 top-level `session_data` keys, the `props` schema, and targeted lookups in `docs/cave_api_docs/`.
2. **Copy validated patterns**: Pick the closest working examples in `cave_api/examples/` via [examples](../examples/SKILL.md) instead of constructing schemas from memory.
3. **Use specialized builders where relevant**:
   - Pane / draggable grids and containers → [layout-design](../layout-design/SKILL.md)
   - Grouped charts and date hierarchies (`GroupsBuilder`, `DateGroupsBuilder`) → [data-building](../data-building/SKILL.md)
4. **Route commands cleanly**:
   - Always handle `command == "init"` (and handle `"reset"` identically if you want a clean reset).
   - Wire buttons or controls with `"apiCommand"` to dedicated `elif command == "...":` branches, using `socket.notify(...)` for user feedback on long-running or completed actions.
   - Raise a descriptive exception for unrecognized commands.
5. **Iterate**: Once the initial app is working, follow [add-feature](../add-feature/SKILL.md) for subsequent UI controls, commands, and enhancements.
6. **Early User Feedback**: For most apps, the first working vertical slice should be a simple but complete end-to-end flow: load data, run a model or computation, and display results in the browser. Get user feedback early before adding more features.
   - You should also add a reset button for most apps that calls the `reset` or `init` command, so the user can clear session state and re-run the app from scratch quickly after changes. 

---

## 6. Format, Test, Validate, and Run

Never run `python` on the host or raw `docker` commands — run everything via the `cave` CLI:

1. **Add tests for custom commands**: `tests/init.py` automatically tests whatever `cave_api/api.py` exports for `command="init"`. If your app adds custom commands (e.g. `run_model`), add a test file per [add-test](../add-test/SKILL.md).
2. **Format first, then test**:
   ```sh
   cave prettify
   cave test init.py
   ```
   (And run `cave test test_<command>.py` for any new command tests.) See [lint](../lint/SKILL.md), [test](../test/SKILL.md), and [data-validation](../data-validation/SKILL.md).
   - If you added new dependencies in step 2 and `cave test` reports `ModuleNotFoundError`, confirm with the user before running `cave task reset` (see [add-dependencies](../add-dependencies/SKILL.md) and [task](../task/SKILL.md)).
3. **Run and verify in the browser**:
   - Start (or restart, if `pyproject.toml` or `cave_api/data/` changed) the app with `cave run` and verify at `http://localhost:8000/cave/` — see [run](../run/SKILL.md).
   - If the browser still displays cached state from the example selector, create a new session or trigger a session reset in the UI (only run `cave reset` after explicit user confirmation, as it wipes the local database — see [cave-cli](../cave-cli/SKILL.md)).
4. **Debug any issues**:
   - Inspect live errors concisely with `cave logs -e -n 50` or task logs with `cave logs -t -n 50` — see [debug](../debug/SKILL.md).

Report back to the user with a summary of:
- Files created or modified (`cave_api/api.py`, `cave_api/src/...`, `cave_api/data/...`, `pyproject.toml`, `tests/...`)
- Any dependencies added (with confirmation)
- Tests run and validation status
- Any remaining open questions or suggested next features

---

## See Also

- [add-dependencies](../add-dependencies/SKILL.md) — Adding Python requirements to `pyproject.toml` (with user confirmation).
- [add-feature](../add-feature/SKILL.md) — Iterating on features, controls, and commands after initial app setup.
- [api-reference](../api-reference/SKILL.md) — `execute_command`, `session_data` keys, `props` schema, and `docs/cave_api_docs/`.
- [examples](../examples/SKILL.md) — Categorized index of validated examples in `cave_api/examples/`.
- [layout-design](../layout-design/SKILL.md) — Grid and container layouts for panes and draggables.
- [data-building](../data-building/SKILL.md) — `GroupsBuilder` and `DateGroupsBuilder` for `groupedOutputs`.
- [lint](../lint/SKILL.md) / [test](../test/SKILL.md) / [add-test](../add-test/SKILL.md) / [data-validation](../data-validation/SKILL.md) — Formatting, testing, and schema validation.
- [run](../run/SKILL.md) / [task](../task/SKILL.md) / [debug](../debug/SKILL.md) / [cave-cli](../cave-cli/SKILL.md) — Running, rebuilding, and debugging in Docker.
