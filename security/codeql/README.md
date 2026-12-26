# CodeQL static analysis

Second static analysis tool for Assignment 2, exercise 2 (compared with the
Semgrep workflow in `security/semgrep/`). Findings are intentionally kept raw —
the "VULN" code must stay untouched so the TP/FP/FN analysis can be done on
real results. Nothing is suppressed or dismissed.

## Setup and query suite choice

- **Language**: `python` with `build-mode: none` — the app is interpreted
  Python with no build step, so the "none" build mode is the documented choice.
- **Query suite**: `security-extended` — GitHub's extended security suite.
  It includes the default security queries plus lower-severity/experimental
  ones, giving broader coverage for the comparison with Semgrep without
  going as noisy as `security-and-quality` (which is dominated by
  code-quality/maintainability alerts, not vulnerabilities).
- **Scope**: a custom CodeQL config file (`.github/codeql/codeql-config.yml`,
  passed to the init action via `config-file`) restricts analysis to `python/`.
  `paths` / `paths-ignore` in the config file are the documented way to scope
  CodeQL analysis; `readings/` is course material and is excluded.

## Where to find the results

- **Code scanning** (*Security* → *Code scanning*): the `analyze` step uploads
  SARIF automatically. On pull requests the findings appear on the PR's
  *Checks* → *Code scanning results* and as inline annotations in *Files
  changed*; alerts attach to the default branch once merged.
- **Workflow artifact**: each run saves the raw SARIF as the `codeql-sarif`
  artifact (Actions → run → Artifacts), or:
  `gh run download <run-id> -n codeql-sarif`.
- The job passes on findings (they are expected); only real CodeQL errors fail it.

## Reproducing locally

Requires the [CodeQL CLI](https://docs.github.com/en/code-security/code-scanning/using-the-codeql-cli-to-scan-your-code) (a pack download, not an account):

```sh
# 1. Get the CodeQL bundle (adjust version/path as needed)
gh release download --repo github/codeql-cli-binaries latest -p 'osx64.zip'
unzip osx64.zip && export PATH="$PWD/codeql:$PATH"

# 2. Create the database (Python needs no build)
codeql database create db --language=python --source-root=. python/

# 3. Run the same queries the workflow uses
codeql database analyze db \
  codeql/python-queries:codeql-suites/python-security-extended \
  --format=sarifv2.1.0 --output=codeql-results.sarif
```

(Not yet run locally in this environment — the CLI was not installed here;
see "Confirmed limits" for what the CI run still needs to show.)

## Confirmed limits (relevant for the TP/FP/FN analysis)

- **Jinja templates are not analyzed.** CodeQL's Python extraction covers
  Python source files; HTML/Jinja templates are not a supported target, so
  template-level issues (e.g. missing autoescaping, unescaped `|safe` output)
  are out of CodeQL's scope here. Semgrep's generic rules in `p/default` do
  reach the templates (confirmed: it produced a finding in
  `python/app/templates/part1.html`), which is a concrete difference to
  discuss in the comparison.
- **Data read back from the database is not tracked.** CodeQL's taint
  tracking models user input (request, files, environment) as sources; rows
  read back from PostgreSQL via psycopg2 are not sources, so second-order
  SQL injection (payload stored, re-read, then used in another query) is
  expected to be missed. Verify empirically against the CI results once
  parts 1.2/1.3 and Add Book are merged — those misses are the false
  negatives we discuss in the report.

The workflow lives at `.github/workflows/codeql.yml` and the config at
`.github/codeql/codeql-config.yml`.
