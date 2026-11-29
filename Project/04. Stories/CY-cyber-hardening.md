# Story CY — Cyber hardening of the deployment (firewall, Fail2ban, ClamAV)

- **Owner:** Ambroise (cyber referent) · **Date:** 2026-11-29 · Drafted with Claude Code (see `AI_USE.md`)
- **Status:** Implemented, all tests green on 2026-11-29 — waiting for human review (GATE 2) and the human-executed EH-01, EH-03, EH-13 runs
- **Branch:** `feat/cyber-hardening` (personal repo; proposal for the group afterwards)
- **Requirements:** SR-CONF-07 (firewall), SR-AUTH-08 (Fail2ban), SR-FILE-05 (ClamAV), SR-COMM-01…03 (TLS at the edge), SR-AC-05 (framework docs not reachable) — see `../03. Frameworks/cyber_requirements.md`

## Why

Evan's application (merged from the group branch `login_branch`) already has strong application
controls: hashed passwords, CSRF tokens, a per-address login throttle, upload type checks and an
audit log. What was missing sits **around** the application, in the deployment:

| Gap | Framework | What this story adds |
|---|---|---|
| Every listening port is reachable; no host firewall | Cyber Essentials *Firewalls* | nftables default-deny on the edge, only 80 and 443 in |
| A guessing tool only meets the in-memory throttle | Cyber Essentials *User Access Control* (brute-force protection) | Fail2ban bans the address at the firewall |
| Uploaded files are type-checked but not scanned | Cyber Essentials *Malware Protection* | ClamAV scans every upload before it is stored |
| Plain HTTP on port 3000 | CAF B3.b, OWASP ASVS V9 | TLS 1.2+ edge with HTTP → HTTPS redirect and HSTS |

## Design in one picture

```
 browser / outside ──80/443──▶ ┌ edge (nginx: TLS, static front, /api proxy) ┐
                               │ guard (same network namespace):            │
                               │   nftables  = Linux firewall (80, 443 only) │
                               │   Fail2ban  = reads the edge access log,    │
                               │               bans an address in nftables  │
                               └──────────────┬──────────────────────────────┘
                                              │ app network
                                         backend (FastAPI) ──scan network──▶ clamav (clamd :3310)
                                              │ data network (internal)
                                         database (MySQL)
```

Started with the **cyber profile**: `docker compose -f compose.yaml -f compose.cyber.yaml up`.
Evan's `compose.yaml` stays unchanged, so the group can adopt the overlay as one pull request.

## Acceptance criteria (one test per checkbox)

### CY-01 — Linux firewall on the edge (SR-CONF-07, SR-COMM-01…03)

- [x] AC1 Only the edge publishes ports on the host, and only 80 and 443, bound to `127.0.0.1`.
- [x] AC2 The firewall is loaded in the edge: inbound policy `drop`, only TCP 80 and 443 accepted.
- [x] AC3 A port that listens inside the edge (health port 8081) cannot be reached from another container.
- [x] AC4 Port 80 redirects to HTTPS; HTTPS serves the app with TLS 1.2 or 1.3 only and HSTS.
- [x] AC5 The framework documentation (`/api/docs`, `/api/openapi.json`) is not reachable through the edge.

### CY-02 — ClamAV scans every upload (SR-FILE-05)

- [x] AC1 The EICAR antivirus test file sent as an attachment is refused (422) with a generic message.
- [x] AC2 A clean file is still accepted (201).
- [x] AC3 Each detection writes an audit event `malware_detected` that the organisation admin can see.
- [x] AC4 If the scanner cannot be reached, the upload is refused (503): fail closed (backend unit test).

### CY-03 — Fail2ban bans at the firewall (SR-AUTH-08)

- [x] AC1 Fail2ban runs in the edge with the jail `whatsup-login` (10 failures in 5 minutes → 10-minute ban).
- [x] AC2 The filter counts a refused login (401, 403, 429 on `POST /api/auth/login`) and ignores everything else.
- [x] AC3 A banned address can no longer open a connection to 80 or 443.
- [x] AC4 Another address keeps working while the first one is banned; after unban the first works again.

The automated tests prove the **mechanism** (filter, ban action, firewall). The end-to-end check
"ten wrong passwords → banned" is a human-executed step of the ethical-hacking plan
(EH-03, bounded to 20 attempts, `Ethical-Hacking-scenario.md`).

## Test layers

| Layer | File | Proves |
|---|---|---|
| Requirement (static) | `test/requirement_tests/test_req_cyber.py` | Configuration files say what the requirements say |
| Smoke | `test/smoke/test_smoke_cyber.py` | Edge, guard, ClamAV are up and wired |
| Acceptance | `test/acceptance/test_cy01_firewall.py`, `test_cy02_antivirus.py`, `test_cy03_fail2ban.py` | One test per checkbox above |
| Monkey | `test/monkey_tests/test_monkey_cyber.py` | Random uploads and random requests never break the edge or the scanner |
| Backend unit | `src/backend/tests/test_malware_scan.py` | Scanner client: clean, infected, unreachable |

Run: `bash test/run-tests.sh cyber`.

## Results (2026-11-29, development run — not assessment evidence)

| Check | Result |
|---|---|
| Tests first | `b6fe18d` failing tests committed before the code (17 requirement + 5 backend tests red) |
| `bash test/run-tests.sh cyber` | 29 passed |
| Requirement tests (static) | 141 passed, 2 expected failures (development stack: plain HTTP :3000, backend docs) |
| Backend unit tests | 41 passed (6 new for the scanner) |
| Ban check (`test/reports/cyber/ban-check.json`) | before ban 200 · banned 000 · other address 200 · after unban 200 |
| Kali outside view (dry run) | 80 and 443 open, 65 533 ports filtered; TLS 1.2 and 1.3 only; 301 to HTTPS; HSTS + CSP |
| Memory with the cyber profile | about 1.5 GB (ClamAV 0.95 GB, MySQL 0.44 GB, others under 0.07 GB each) |

The assessment evidence (EH-01, EH-03, EH-13) is captured by a team member who runs the
commands, as `AI_USE.md` requires.

## Findings for the group (not changed here)

- `infrastructure/database/dev/sample-attachment.txt` was missing from `login_branch`, so
  `dev-seed` failed; restored here with the exact text that `seed.sql` expects.
- `src/backend/app/dev_database.py` builds `ALTER TABLE` statements with f-strings (CR-06, known gap):
  names come from code, but migrations would be safer.
- The backend still serves `/api/docs` and `/api/openapi.json` (SR-AC-05); the edge blocks them.
- `test/acceptance/test_fe02_login.py` no longer finds the "Password" field since the login screen
  was rewritten on 2026-11-27 (FE-02 test to update).
