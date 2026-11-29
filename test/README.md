# WhatsUp — tests (smoke, acceptance, requirement, monkey, cyber, ethical hacking)

All layers run **inside Docker**, so nothing needs installing on Windows (no Python, no Node, no
browser driver):

- **smoke/**: is the stack up and wired? (nginx, SPA, `/api` proxy, FastAPI, MySQL, headers, browser boot)
- **acceptance/**: does each backlog issue behave as agreed? One test per acceptance checkbox:
  `test_cy02_ac1_…` = story CY-02, 1st checkbox.
- **requirement_tests/**: does the code respect `Project/03. Frameworks/cyber_requirements.md`?
  - the 20 coding rules (CR-01 to CR-20) over the whole repository, with the same engine as the hooks
  - configuration: nginx headers, containers, published ports, secrets, exact versions, the cyber profile
  - the requirement document itself: every requirement tagged, verified and with a status
  - known gaps are marked "expected to fail" and turn red the day they are fixed
- **monkey_tests/**: does random use break anything? Seeded and reproducible (same seed, same walk).
- **cyber** (marker): the same layers for story CY — firewall, Fail2ban, ClamAV — on the cyber profile.
- **ethic_cyber_tests/**: a Kali Linux container that looks at the edge from **outside** the
  application (ports, TLS, headers). The attack scenarios themselves stay human-led
  (`Project/04. Stories/Ethical-Hacking-scenario.md`).

Two stacks:

| Stack | Started by | What runs |
|---|---|---|
| Development | `bash test/run-tests.sh` | Evan's `compose.yaml`: database, backend, front on http://127.0.0.1:3000 |
| Cyber profile | `bash test/run-tests.sh cyber` | the same + `compose.cyber.yaml`: edge on **https://127.0.0.1** (80 and 443 only), guard (nftables firewall + Fail2ban), ClamAV |

---

## Part 1. Run the tests

### From WSL (Ubuntu) or Git Bash: one command

1. Open the Ubuntu terminal.
2. Go to the project:

   ```bash
   cd "/mnt/c/Users/USER05/Nextcloud/Shared/16.Ambroise/vscode/Project_Whatsup"
   ```

3. Run the development suites:

   ```bash
   bash test/run-tests.sh
   ```

   Or only one layer: `bash test/run-tests.sh smoke`, `acceptance`, `requirements` or `monkey`.

You should see:

- `== Starting the stack …`, then the containers become `Healthy`
- one dot per test (an `x` marks a known gap), then a line like `133 passed, 2 xfailed`
- `== Done. JUnit report: test/reports/junit.xml`

The first run takes several minutes, because it downloads the Playwright image (about 2 GB).

### The cyber profile (story CY): firewall, Fail2ban, ClamAV

```bash
bash test/run-tests.sh cyber
```

What it does, in order:

1. Starts the cyber profile (first time: builds the edge, the guard and the Kali-free test images).
2. Loads Evan's demo accounts (`bob`, `bobadmin`, … password `password`, local data only).
3. Runs `test/cyber-probe.sh`, which writes evidence to `test/reports/cyber/`
   (live firewall rules, Fail2ban jail, a real ban and unban of a test address).
4. Runs the tests marked `cyber`.

You should see a line like `40 passed` and the evidence files in `test/reports/cyber/`.

Open the app in the browser at **https://127.0.0.1** (not `localhost`). The browser warns about
the certificate: it is the coursework's own local CA (`SR-COMM-01`). Its fingerprint is printed
by `docker compose -f compose.yaml -f compose.cyber.yaml logs edge-init`.

> **If you type 10 wrong passwords in your browser, Fail2ban bans you for 10 minutes.** That is the
> feature working. To lift the ban at once:
> `docker compose -f compose.yaml -f compose.cyber.yaml exec guard fail2ban-client unban --all`

### The Kali container: the edge seen from outside

```bash
bash test/run-tests.sh ethic
```

It starts the cyber profile, then runs `test/ethic_cyber_tests/check-edge.sh` in Kali. Kali is
only on the `outside` network: the edge is the one service of the stack it can reach.

You should see:

- `80/tcp open` and `443/tcp open`; every other port `filtered` (the firewall drops them)
- `TLSv1.2 enabled` and `TLSv1.3 enabled`; SSLv2, SSLv3, TLSv1.0 and TLSv1.1 `disabled`
- `HTTP/1.1 301` with `Location: https://edge/`, then `HTTP/2 200` with HSTS, CSP and the other headers
- the evidence folder `test/reports/ethic/<date-time>/` (keep it for the assessment report)

For the human-led scenarios (EH-01 to EH-17), open a Kali shell on the same network:

```bash
docker compose -f compose.yaml -f compose.cyber.yaml -f test/compose.test.yaml -f test/compose.cyber.test.yaml --profile kali run --rm kali
```

Before using any tool, read the rules of engagement in
`Project/04. Stories/Ethical-Hacking-scenario.md` §1. The only authorised target is your own local
stack (`edge`). Humans run the scenarios and capture the evidence.

### From PowerShell: two commands (development stack)

```powershell
cd "C:\Users\USER05\Nextcloud\Shared\16.Ambroise\vscode\Project_Whatsup"
docker compose -f compose.yaml -f test/compose.test.yaml --profile test up --build --detach --wait frontend
docker compose -f compose.yaml -f test/compose.test.yaml --profile test run --rm --build tests python -m pytest -m "not cyber"
```

If `.env` does not exist yet, copy it first: `copy .env.example .env`.

### Stop everything

Development stack:

```bash
docker compose -f compose.yaml -f test/compose.test.yaml down
```

Cyber profile:

```bash
docker compose -f compose.yaml -f compose.cyber.yaml -f test/compose.test.yaml -f test/compose.cyber.test.yaml down
```

Database data is kept in the `mysql_data` volume. If the database was created by an older version
of the project (tables missing, HTTP 503 everywhere), add `-v` to the `down` command once: it
deletes the local volumes and the next start recreates them from `infrastructure/database/init/`.

---

## Part 2. Set up the PC (Windows 11 + Docker Desktop + WSL)

Do this once. Each step is one action.

### 2.1 Docker Desktop uses WSL 2

1. Open Docker Desktop.
2. Click the gear icon (**Settings**).
3. Click **General**.
4. Check that **Use the WSL 2 based engine** is ticked.

### 2.2 Give Ubuntu access to Docker

1. In Docker Desktop **Settings**, click **Resources**.
2. Click **WSL integration**.
3. Turn on the switch next to **Ubuntu**.
4. Click **Apply & restart**.
5. In the Ubuntu terminal, type `docker version`.

You should see two blocks: **Client** and **Server**. If you see `command not found`, repeat 2.2.

### 2.3 Memory (16 GB PC)

Docker Desktop gets half of the PC's memory by default (8 GB here). The cyber profile with the
tests needs about 3 to 5 GB at its peak (ClamAV alone 1.2 to 1.6 GB). Nothing to change.

### 2.4 Let WSL reach the app (only needed for tools run directly in WSL)

The test runner and the Kali container do not need this, because they run inside Docker.

1. In Windows, open Notepad.
2. Paste:

   ```ini
   [wsl2]
   networkingMode=mirrored
   ```

3. Save as `C:\Users\USER05\.wslconfig`. Choose **All files**, not `.txt`.
4. In PowerShell, run `wsl --shutdown`.
5. Open Ubuntu again and run `curl -s http://127.0.0.1:3000/healthz`.

You should see: `ok` (the development stack must be running).

---

## Reference: which test checks what

| Test file | Checks | Story / SR |
|---|---|---|
| `smoke/test_smoke_stack.py` | healthz, index, SPA deep link, JS bundle, `/api/health`, baseline headers, browser boot | B0 · SR-CONF-01 (regression guard) |
| `smoke/test_smoke_cyber.py` | HTTP→HTTPS, app over TLS, `/api/health` through the edge, clamd PING, services healthy | CY · SR-COMM-01, SR-FILE-05 |
| `acceptance/test_acceptance_live.py` | live auth endpoints answer and require a session | FE-02 |
| `acceptance/test_fe02_login.py` | live login form, generic error, expired-session notice | FE-02 · SR-AUTH-03 |
| `acceptance/test_cy01_firewall.py` | AC1 to AC5: only 80/443 published, nftables default-deny, internal port dropped, TLS + HSTS, docs blocked | CY-01 · SR-CONF-07, SR-COMM-01…03, SR-AC-05 |
| `acceptance/test_cy02_antivirus.py` | AC1 to AC3: EICAR refused, clean file accepted, detection audited | CY-02 · SR-FILE-05, SR-LOG-01 |
| `acceptance/test_cy03_fail2ban.py` | AC1 to AC4: jail limits, filter, banned address blocked, other address fine, unban | CY-03 · SR-AUTH-08 |
| `requirement_tests/test_req_coding_rules.py` | CR-01 to CR-20 hold in every in-scope file; known gaps still open; every `cyber-allow` justified; the hook really blocks | §4 of cyber_requirements.md |
| `requirement_tests/test_req_config.py` | CSP and headers, `server_tokens off`, `.env` ignored, non-root containers, pinned images, loopback-only ports, internal database network, exact versions, supported runtimes, password minimum 12 | SR-CONF-01 to 06 · SR-DEP-01/03 · SR-AUTH-01 |
| `requirement_tests/test_req_cyber.py` | the cyber profile's files: firewall ruleset, jail and filter, edge TLS/HSTS/headers/docs, ClamAV wiring, scan before write, pinned images | CY · SR-CONF-07, SR-AUTH-08, SR-FILE-05, SR-COMM-01…03 |
| `requirement_tests/test_req_build.py` | live bundle without mock code, no inline script, headers served, no version banner, safe 404 | SR-FE-02/06 · SR-CONF-01/02 · SR-ERR-01 |
| `requirement_tests/test_req_catalogue.py` | every requirement has level, tags, verification and status; tags use real identifiers; CR list = hook engine | the document itself |
| `monkey_tests/test_monkey_ui.py` | 3 seeded random walks on the live UI (60 actions each, some signed in) | SR-FE-07 · SR-ERR-01 · SR-VAL-01 |
| `monkey_tests/test_monkey_cyber.py` | random uploads never break the scanner; random requests never break the edge or open the firewall | CY · SR-FILE-05, SR-CONF-07 |
| `../src/backend/tests/test_malware_scan.py` | scanner client: clean, infected (audited), avatar, unreachable → 503, required but unset → 503, off when not configured | CY-02 AC4 · SR-FILE-05 |
| `ethic_cyber_tests/check-edge.sh` (Kali) | outside view: open ports, TLS protocols, redirect, headers, certificate | EH-01, EH-13 |

Archived (not collected): `archive/mock/` holds the tests of the former mock front-end.

Backend unit tests: `docker build --target test -t whatsup-backend-test src/backend` then
`docker run --rm whatsup-backend-test`.
