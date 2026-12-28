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
| **Baseline scan** (`zap-baseline.py`) | Passive crawl of every reachable page (logged in, see below); fast, fully unattended, and runs in CI without an interactive proxy. Covers all pages of Exercise 1: `/`, `/sign_in` (login forms), `/part2.html`, `/part3.html`, `/sign_up`. |
| **Container runs on the compose network** | ZAP is dynamic, so it needs a live target. The workflow starts the app with the same `docker-compose-python-psql.yml` used locally and attaches the ZAP container to the compose network, targeting `http://web:5000` directly. |
| **Reports: JSON + HTML + Markdown** | JSON feeds the TP/FP classification table; HTML is browsable; Markdown is diffable in PRs. |
| **No fail on findings** | Findings are expected (intentional "VULN" code). Exit codes 0 (clean), 1 (FAILs) and 2 (WARNs) mean the scan ran, so the job passes. Exit code >= 3 means ZAP itself failed (invalid options, target unreachable) and fails the job. |

The baseline is **passive only**: it spiders the app and inspects the
responses, but never sends attack payloads. Alerts relevant to this app:
missing Content Security Policy and other security headers, cookies without
HttpOnly/Secure flags, missing anti-CSRF tokens, autocomplete on password
fields and session ID in URL rewrite. It does **not** detect the SQL injection
or XSS in the "VULN" code; that would need an active (full) scan.

Authentication: Part 1.2 and 1.3 are behind login. Before the scan, the
workflow signs up a `zapuser` account, logs in through the GET login form and
passes the session cookie to ZAP with a `replacer` rule (`-z`), so every
request ZAP sends is logged in and the protected pages are scanned too.
`/logout` is excluded (`globalexcludeurl`): otherwise the spider submits the
logout form and ZAP switches to the logged-out cookie the app sends back.

## Reproduce locally

From the repository root (Docker, no account or token needed):

```sh
# 1. Start the app (creates .env from the example if needed)
cp -n .env.example .env || true
python3 -c "import secrets; open('.env','a').write('FLASK_SECRET_KEY=' + secrets.token_hex(32) + '\n')"
docker compose -f docker-compose-python-psql.yml -p ss2 up -d --build

# 2. Log in a scan user and keep its session cookie
curl -s -c cookies.txt --form-string 'username=zapuser' \
  --form-string 'password=zapScan!2026' --form-string 'confirm_password=zapScan!2026' \
  http://localhost:8080/sign_up >/dev/null
curl -s -c cookies.txt \
  'http://localhost:8080/part1_vulnerable?v_username=zapuser&v_password=zapScan%212026' >/dev/null
SESSION=$(awk '$6=="session"{print $7}' cookies.txt)

# 3. Run ZAP on the compose network, same command as CI
mkdir -p zap-results && chmod 777 zap-results
docker run --rm --network ss2_default \
  -v "$PWD/zap-results:/zap/wrk:rw" \
  zaproxy/zap-stable:latest \
  zap-baseline.py -t http://web:5000 \
  -J zap-results.json -r zap-report.html -w zap-report.md -a \
  -z "-config globalexcludeurl.url_list.url(0).regex=.*/logout.* -config globalexcludeurl.url_list.url(0).description=logout -config globalexcludeurl.url_list.url(0).enabled=true -config replacer.full_list(0).description=auth -config replacer.full_list(0).enabled=true -config replacer.full_list(0).matchtype=REQ_HEADER -config replacer.full_list(0).matchstr=Cookie -config replacer.full_list(0).regex=false -config replacer.full_list(0).replacement=session=${SESSION}"
```

If the app is already running (`docker ps` shows `web` and `db`), step 1 fails
because the container names `db` and `web` are taken. Skip step 1, run step 2
as is, and run step 3 on the running app's network instead:

```sh
mkdir -p zap-results && chmod 777 zap-results
docker run --rm --network secure_software_assignment2_default \
  -v "$PWD/zap-results:/zap/wrk:rw" \
  zaproxy/zap-stable:latest \
  zap-baseline.py -t http://web:5000 \
  -J zap-results.json -r zap-report.html -w zap-report.md -a \
  -z "-config globalexcludeurl.url_list.url(0).regex=.*/logout.* -config globalexcludeurl.url_list.url(0).description=logout -config globalexcludeurl.url_list.url(0).enabled=true -config replacer.full_list(0).description=auth -config replacer.full_list(0).enabled=true -config replacer.full_list(0).matchtype=REQ_HEADER -config replacer.full_list(0).matchstr=Cookie -config replacer.full_list(0).regex=false -config replacer.full_list(0).replacement=session=${SESSION}"
```

`secure_software_assignment2_default` is the network when the app was started
from this folder without `-p`; `docker inspect web` shows it.

All pages of the app are scanned; `readings/` and the PostgreSQL container are
not targets (only the `web` service is exposed to ZAP).

## Where to find the results

- **Workflow runs**: GitHub → repository → *Actions* → "OWASP ZAP dynamic scan".
  Findings do **not** fail the job; a ZAP failure (exit code >= 3) does.
  Each run also prints the alert summary in the job log.
- **Artifacts**: each run uploads the artifact `zap-results` with
  `zap-results.json`, `zap-report.html` and `zap-report.md`.
- GitHub Issues are disabled (`allow_issue_writing` is not set), to keep the
  raw alerts for the report instead of filing one issue per alert.

The workflow itself lives at `.github/workflows/zap.yml`.
