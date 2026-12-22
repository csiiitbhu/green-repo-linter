# Green Repo Linter

Green Repo Linter is a static analysis CLI tool that inspects a repository (from a GitHub URL or local folder) for common software and repository habits that waste storage, bandwidth, compute, or energy. Instead of executing code or acting as a CO2 calculator, it applies lightweight heuristic checks across 12 rules, skips rules that do not apply, calculates a green score out of 100 with a letter grade, and prints findings alongside actionable fixes and source links.

## How It Works

1. **Load & Target:** Takes a repository target (such as a GitHub URL or local directory path), clones remote repositories into a temporary directory when needed, and discovers rule classes in `greenlint/rules/`.

2. **Evaluate Applicable Rules:** Calls `applies(repo)` on each rule and runs `check(repo)` only on rules that apply to the repository.

3. **Score & Report:** Deducts points for triggered rules based on severity (`High`: 12 pts, `Medium`: 7 pts, `Low`: 5 pts; total across all 12 rules = 100 pts), computes the score and letter grade, and displays findings with explanations, fixes, and references.

## Installation & Setup

1. **Clone the repository and create a virtual environment:**

   ```
   git clone <repo-url>
   cd green-repo-linter
   python -m venv venv
   
   ```

2. **Activate the virtual environment:**

   * **macOS / Linux:**

     ```
     source venv/bin/activate
     
     ```

   * **Windows (PowerShell):**

     ```
     venv\Scripts\Activate.ps1
     
     ```

3. **Install dependencies:**

   ```
   pip install pytest
   
   ```

## Running the Linter & Tests

### Run Against a Repository

Run the CLI entrypoint against a repository URL or local folder:

```
python main.py <github-url-or-local-path>

```

For example, against local sample repositories:

```
python main.py tests/sample_repos/bad
python main.py tests/sample_repos/good

```

### Run the Test Suite

```
python -m pytest

```

### Scoring & Grades

* **Point values by severity:** `High` = 12 points, `Medium` = 7 points, `Low` = 5 points (12 rules = 100 points total).

* **Score formula:** Rules that do not apply are excluded from the denominator; any rule with at least one finding loses all of its points:
  

  $$
  \text{Score} = 100 \times \frac{\text{points kept}}{\text{points that applied}}
  $$

* **Grades:** `A` (90–100), `B` (75–89), `C` (60–74), `D` (40–59), `F` (below 40).

## Rules Reference (All 12 Rules)

| ID | Rule | Category | Severity | What It Checks | Suggested Fix | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **D1** | Heavy base image | Docker | High | `FROM` uses a heavy OS (`ubuntu`, `debian`, `centos`, `fedora`) or unslimmed language image (e.g., `python:3.12`) without `slim`/`alpine`; skips `scratch`, `distroless`, and `busybox`. | Use a slim or minimal variant (e.g., `python:3.12-slim`). | 
| **D2** | No multi-stage build | Docker | Medium | Single-stage `Dockerfile` that installs build tools or runs build commands (`gcc`, `build-essential`, `npm run build`, `mvn package`). | Use a multi-stage build and copy only build artifacts into the final image. | 
| **D3** | Missing `.dockerignore` | Docker | Medium | A `Dockerfile` exists without a `.dockerignore` file next to it. | Add a `.dockerignore` excluding `.git`, `node_modules`, `venv`, and similar folders. | 
| **D4** | Careless `apt-get` | Docker | Low | `apt-get install` without `--no-install-recommends`, or missing `/var/lib/apt/lists` cleanup in the same `RUN`. | Pass `--no-install-recommends` and clean `/var/lib/apt/lists` in the same `RUN` step. | 
| **C1** | No dependency caching | CI | High | Workflow runs `npm`, `pip`, `yarn`, `mvn`, or `gradle` installs without `actions/cache` or a `cache:` option on a setup action. | Enable dependency caching (e.g., `cache: pip` on `setup-python` or `actions/cache`). | 
| **C2** | Outdated runs not cancelled | CI | Medium | Workflow lacks a `concurrency` block configured with `cancel-in-progress: true`. | Add a `concurrency` group with `cancel-in-progress: true`. | 
| **C3** | Runs on every push | CI | Medium | Workflow triggers on `push` without `paths:` or `paths-ignore:` filters. | Add `paths:` or `paths-ignore:` filters so CI runs only for relevant changes. | 
| **R1** | Large files committed | Repo | High | Any file larger than 5 MB in the repository (ignoring `.git`). | Remove or compress large files, host elsewhere, or use Git LFS. | 
| **R2** | Generated files committed | Repo | High | Presence of `node_modules`, `venv`, `.venv`, `__pycache__`, `dist`, or `build` directories, or a missing root `.gitignore`. | Remove generated/dependency folders from the repo and add them to `.gitignore`. | 
| **W1** | Unoptimised images | Web | Medium | In web projects (`package.json` or `.html` files), `.png`, `.jpg`, or `.gif` files larger than 200 KB. | Compress, resize, or convert images to modern formats like WebP or AVIF. | 
| **P1** | Polling loops | Code | Medium | A `while True` loop calling `time.sleep` with a delay under 5 seconds. | Prefer events or webhooks, or use longer intervals with backoff. | 
| **P2** | `SELECT *` | Code | Low | `SELECT` queries in `.py`, `.js`, `.ts`, `.java`, or `.sql` files. | Select only the specific columns needed. | 

## How to Add a New Rule

Rules are discovered automatically from `greenlint/rules/`—you do not need to register them in a central list.

1. **Create a rule file** in `greenlint/rules/` (for example, `greenlint/rules/d1_heavy_base.py`) containing one class that subclasses `Rule` from `greenlint.models`:

   * Set class attributes: `id`, `name`, `category`, `severity` (`"high"`, `"medium"`, or `"low"`), a one-sentence `why`, a one-sentence `fix`, and `source`.

   * Implement `applies(self, repo: Path) -> bool` returning `False` when the rule is not relevant to the repository.

   * Implement `check(self, repo: Path) -> list[Finding]` returning `Finding(file=..., line=..., text=...)` items (with relative POSIX paths and `line=0` for file/folder-level findings) or `[]` when clean.

2. **Add sample fixtures** under `tests/sample_repos/bad/` (triggering the rule) and `tests/sample_repos/good/` (not triggering the rule).

3. **Add unit tests** in `greenlint/tests/` (for example, `test_<rule_name>.py`) and run `python -m pytest`.

4. **Submit via pull request** on a dedicated branch (such as `rule/<id>-<short-name>`) for peer review before merging into `main`.