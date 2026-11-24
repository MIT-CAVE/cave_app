---
name: add-dependencies
description: Add or update Python dependencies (requirements) for the CAVE API in pyproject.toml under [project.optional-dependencies] api. Use whenever custom app code or user-provided scripts need third-party Python packages not already installed in the container.
---

# Adding Python Dependencies

API-specific Python packages are managed in `pyproject.toml` under `[project.optional-dependencies]` → `api`, and installed inside Docker via `uv sync --no-install-project --extra api` (see `Dockerfile`). You should not run this uv sync, but rather expect the appropriate `cave` CLI commands to rebuild the container after adding dependencies.

To debug issues after adding requirements, you can use `cave run --verbose` to get verbose (including docker) logs. You may need to kill the server and restart it to see the updated dependencies take effect. 

If you are adding a package that requires system libraries, you may need to add those to the Dockerfile and rebuild the container.

> [!IMPORTANT]
> **Always ask the user before adding dependencies.** Never edit `pyproject.toml` to install new packages without listing the proposed packages, explaining why each is needed, and getting explicit user confirmation first.

> [!CAUTION]
> **No Host `pip` / `uv` or Raw Docker Commands:**
> - Never install packages on the host machine or run raw `docker` commands to test imports.
> - All project dependencies live inside the CAVE Docker environment and are managed through `pyproject.toml` and the `cave` CLI.

---

## 1. Check What Is Already Available

Before proposing any new package, inspect `pyproject.toml` and filter out anything that does not need to be added:

1. **Python standard library** (`json`, `csv`, `math`, `datetime`, `pathlib`, `itertools`, `importlib.resources`, etc.) — built into Python; never add these.
2. **Core dependencies (`[project].dependencies`)** — already installed in the container (e.g. `cave_utils`, `pamda`, `orjson`, `pillow`, `type_enforced`, `Django`). Do **not** add app-specific packages to `[project].dependencies` — that section is reserved for server/framework dependencies (for upgrading `cave_utils`, see [cave-upgrade](../cave-upgrade/SKILL.md)).
3. **Existing API dependencies (`[project.optional-dependencies].api`)** — already installed (e.g. `requests`).
4. **Local project modules** — sibling scripts or helper modules from a user's codebase belong in `cave_api/src/`, not in `pyproject.toml`.

> [!NOTE]
> Watch for **import name vs. PyPI package name** differences when scanning scripts (e.g. `sklearn` → `scikit-learn`, `PIL` → `pillow` [already installed], `yaml` → `pyyaml`, `cv2` → `opencv-python`, `bs4` → `beautifulsoup4`). If an import looks internal, proprietary, or ambiguous, ask the user before assuming a PyPI package name.

---

## 2. Ask the User for Confirmation

Present a concise summary before modifying `pyproject.toml`:

- **Packages to add**: exact PyPI package names and suggested version constraints (e.g., `numpy>=2.0.0,<3.0.0`, `pandas>=2.2.0,<3.0.0`) — or ask if the user prefers specific pins or unpinned versions.
- **Why each package is needed**: which module/feature requires it.
- **Any uncertainties**: ambiguous imports, heavy packages, or optional alternatives.

Wait for explicit approval before editing `pyproject.toml`.

---

## 3. Add Approved Packages to `pyproject.toml`

Add the confirmed packages to the `api` list under `[project.optional-dependencies]`:

```toml
[project.optional-dependencies]
api = [
    "requests>=2.32.2,<3.0.0",
    "numpy>=2.0.0,<3.0.0",
    "pandas>=2.2.0,<3.0.0",
]
```

**Rules:**
- Only add API packages under `[project.optional-dependencies]` → `api`.
- Do **not** create a `requirements.txt` file; the `Dockerfile` installs strictly from `pyproject.toml`.
- Do **not** modify `[project].dependencies` or `[project.optional-dependencies].dev` for API requirements.

---

## 4. Rebuild Containers to Apply Changes

Unlike Python code edits in `cave_api/`, **`pyproject.toml` changes do not hot-reload**. The Docker image must be rebuilt so `uv sync --no-install-project --extra api`  installs the new packages. This happens via the `cave` CLI commands and you should not run `uv sync` or `docker build` manually.

1. **Dev server (`cave run`)**:
   - If `cave run` is currently running, ask the user before stopping it (`cave kill` is in the destructive tier of [cave-cli](../cave-cli/SKILL.md)), then start it again with `cave run` (see [run](../run/SKILL.md)).
2. **Background task runner (`cave test` / `cave prettify`)**:
   - The task runner executes tests in its own container environment. After adding dependencies, the task runner image also needs to be rebuilt so `cave test` can import the new packages.
   - Ask the user for explicit confirmation before running `cave task reset` (this resets the task database/history and rebuilds the task runner container image — see [cave-cli](../cave-cli/SKILL.md) and [task](../task/SKILL.md)).

---

## 5. Verify Installation

Once rebuilt, format and run tests through the `cave` CLI (never host `python`):

```sh
cave prettify
cave test init.py
```

If a test fails or a build error occurs:
- Check recent task output with `cave logs -t -n 50` or server errors with `cave logs -e -n 50` (see [debug](../debug/SKILL.md)).
- **Missing OS/system libraries**: Some compiled Python packages require native system dependencies (e.g. `gcc`, `libgeos-dev`, `libgl1`). If `uv sync` fails during the Docker build due to a missing system library, report the exact build error to the user and ask for confirmation before adding `RUN apt-get update && apt-get install -y <pkg>` to the `Dockerfile` (above `COPY pyproject.toml uv.lock ./`).

---

## See Also

- [start-app](../start-app/SKILL.md) — Converting a freshly initialized app to `cave_api/src/app.py` and inferring dependencies from user scripts.
- [cave-cli](../cave-cli/SKILL.md) — CLI command reference and destructive-action confirmation rules.
- [run](../run/SKILL.md) — Restarting and verifying the live dev server.
- [task](../task/SKILL.md) — Rebuilding the task runner (`cave task reset`) and inspecting task logs.
- [test](../test/SKILL.md) — Running `cave prettify` and `cave test` to verify imports and schemas.
- [debug](../debug/SKILL.md) — Diagnosing `ModuleNotFoundError` and container build errors.
