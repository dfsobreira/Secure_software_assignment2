# OWASP ZAP dynamic scan

Dynamic analysis (OWASP ZAP Community Edition, baseline scan) for Assignment 2,
Part 2.1/2.2. ZAP is the *testing-based* detector required by Part 2.1
(complementing the static analysis tools Semgrep and CodeQL, which have their
own PRs and pipelines). Findings are intentionally kept raw — the intentional
"VULN" code must stay unfixed so the TP/FP/FN analysis in the report can be
done on real results.

## Scan type and why

| Choice | Why |
| --- | --- |
| **Baseline scan** (`zap-baseline.py`) | Passive-scan-first crawl of every reachable page; fast, fully unattended, and runs in CI without an interactive proxy. Covers all pages of Exercise 1: `/`, `/sign_in` (login forms), `/part2.html`, `/part3.html`, `/sign_up`. |
| **Container runs on the compose network** | ZAP is dynamic, so it needs a live target. The workflow starts the app with the same `docker-compose-python-psql.yml` used locally and attaches the ZAP container to the compose network, targeting `http://web:5000` directly. |
| **Reports: JSON + HTML + Markdown** | JSON feeds the TP/FP classification table; HTML is browsable; Markdown is diffable in PRs. |
| **No fail on findings** | Findings are expected (intentional "VULN" code). Only real ZAP errors (exit code >= 4, e.g. target unreachable, ZAP failure) fail the job. |

Baseline alert categories relevant to this app: Content Security Policy and
other missing security headers, cookies without HttpOnly/Secure flags, SQL
injection and XSS (raised by the passive/active rules that run as part of
baseline when the forms are discovered), autocomplete on password fields,
session ID in URL rewrite, and CSP/X-Frame-Options/anti-CSRF token findings.

Note: pages only reachable after authentication would need a ZAP context with
form-based authentication; currently the Part 1.2/1.3 pages are not yet
auth-gated in this app, so the unauthenticated baseline reaches all of them.
If login gating is enforced later, add a ZAP context file (the vulnerable
login is a plain GET form without CSRF, which ZAP's form-based authentication
handles out of the box) and run the baseline with `-c context -U user`.

## Reproduce locally

From the repository root (Docker, no account or token needed):

```sh
# 1. Start the app (creates .env from the example if needed)
cp -n .env.example .env || true
python3 -c "import secrets; open('.env','a').write('FLASK_SECRET_KEY=' + secrets.token_hex(32) + '\n')"
docker compose -f docker-compose-python-psql.yml -p ss2 up -d --build

# 2. Run ZAP on the compose network, same command as CI
mkdir -p zap-results && chmod 777 zap-results
docker run --rm --network ss2_default \
  -v "$PWD/zap-results:/zap/wrk:rw" \
  zaproxy/zap-stable:latest \
  zap-baseline.py -t http://web:5000 \
  -J zap-results.json -r zap-report.html -w zap-report.md -a
```

All pages of the app are scanned; `readings/` and the PostgreSQL container are
not targets (only the `web` service is exposed to ZAP).

## Where to find the results

- **Workflow runs**: GitHub → repository → *Actions* → "OWASP ZAP dynamic scan".
  Findings do **not** fail the job; real ZAP errors (exit code >= 4) do.
  Each run also prints the alert summary in the job log.
- **Artifacts**: each run uploads the artifact `zap-results` with
  `zap-results.json`, `zap-report.html` and `zap-report.md`.
- GitHub Issues are disabled (`allow_issue_writing` is not set), to keep the
  raw alerts for the report instead of filing one issue per alert.

The workflow itself lives at `.github/workflows/zap.yml`.
