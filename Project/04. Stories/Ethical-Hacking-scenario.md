# WhatsUp — Ethical Hacking Scenario (assessment engagement plan, A2–A6)

- **Status:** Proposal v2 — GATE 1 candidate (`validated: yes` required before **any** execution)
- **Dates:** first version 04/11/2026 · **rewritten 03/12/2026** for the application as built (retro stories B1a–B4a)
  and the cyber profile (story CY) · **Owner:** Ambroise (cyber referent) + rotating pairs · Drafted with Claude Code
  (see `AI_USE.md`)
- **Feeds:** Artefact 2 (testing-plan section) · Artefact 3 (assessment report)
- **What changed in v2:** there is no register page, no `alice`, no `#general`, no `:8443` and no WebSocket in the
  real app. The scenarios now use the real routes, screens and demo accounts. EH-17 (live channel) is kept for
  numbering only.

## 1. Authorization and rules of engagement — read first

- **Target:** exclusively the team's WhatsUp instance, running locally in Docker on a team member's
  machine, built from the **assessed build** (proposal D4, pending: `compose.yaml` + `compose.cyber.yaml`, demo seed
  run once, phpMyAdmin off). Nothing else: not the GitHub repositories, not another student's machine.
- **Prohibited:** university infrastructure, third-party services or accounts, real personal
  data, social engineering, denial-of-service/stress testing, brute force beyond the bounded
  lockout probe of EH-03 (≤20 attempts).
- **Humans execute:** per `AI_USE.md` and the group's security-engineering skill, the team
  runs every command; AI assists planning and reporting only. Evidence is captured by the
  executor on their own screen, **the same day, timestamped — never reconstructed later**.
- **Evidence place:** the team's **one private shared place**, never the public repository. Until marking ends,
  no finding, screenshot or report is published (brief: no public disclosure; see `../01. Way_of_working/Way_of_Working.md`).
- **Oracle:** every scenario expects an SR from `../03. Frameworks/cyber_requirements.md` (single requirement source;
  tags show the framework behind each SR) to hold. Repelled attempt → control confirmed (evidence still kept).
  Successful attempt → finding: SR violated, CVSS-scored, remediated, retested.
- **Known weak points:** the private pre-merge audit (03/12/2026) already lists some weak points. The executor
  confirms or refutes them with their own evidence; an AI review is never evidence.

## 2. Method

Tutor's four questions, closed loop: **Q1** what we build (blueprint, retro stories) → **Q2** what
can go wrong (STRIDE, story A1, group threat model) → **Q3** what we do about it (security requirements) →
**Q4** did we do a good job (**this scenario**, the A stories). Scenarios are grouped per
OWASP Testing Guide **v4** category [2] (the edition held in `../03. Frameworks/`, same IDs as the requirements),
labelled per OWASP Top 10:2021 [3]. **One severity scale:** software weaknesses are scored with CVSS 3.1 [4]
(0.1–3.9 Low · 4.0–6.9 Medium · 7.0–8.9 High · 9.0–10 Critical); a non-software issue (process, document) gets the
same four words without a score.

## 3. Environment and baseline recon (feeds Artefact 1)

- **Start the assessed build:** `docker compose -f compose.yaml -f compose.cyber.yaml up --build --detach --wait`,
  then load the demo data once: `docker compose -f compose.yaml -f compose.cyber.yaml --profile devtools run --rm dev-seed`.
  (`bash test/run-tests.sh cyber` does both and also runs the automated tests.)
- **Target URL:** `https://127.0.0.1` (edge, ports 80 and 443 only, nftables firewall, Fail2ban, ClamAV). The
  certificate comes from the coursework's own local CA; it is valid for `127.0.0.1`, `localhost` and `edge`. Record its
  fingerprint (`docker compose -f compose.yaml -f compose.cyber.yaml logs edge-init`). For the HSTS browser check in
  EH-13 use `https://localhost`: browsers ignore HSTS on an IP address.
- **Demo data** (local only, from `infrastructure/database/dev/seed.sql`): one organisation, "Local Development".

| Account | Role | Member of |
|---|---|---|
| `bob` | Employee | both groups · direct chat with `sample_colleague` |
| `sample_colleague` | Employee | both groups · direct chat with `bob` |
| `sample_employee` | Employee | both groups |
| `sample_manager` | Group manager | both groups |
| `bobadmin` | Organisation administrator | both groups |

  Groups: "Sample Project Team" and "Sample Security Review". All accounts use the local development password written
  in `docs/database/README.md`.
- **Setup needed before some rows:**
  - EH-08 cross-organisation rows need a **second organisation** with one admin and one employee. The seed has only one,
    and no route creates an organisation. The pair agrees the exact local setup step at GATE 1 and records it.
  - EH-08 group rows need a group that `sample_employee` is **not** in: `sample_manager` creates it first (Groups screen).
- **Attacker workstation:** browser + devtools, `curl`, Burp Suite Community as proxy,
  `openssl s_client`/`sslscan` for TLS, `nmap -sV` for surface mapping.
- **Kali container** (`test/ethic_cyber_tests/`): joins only the `outside` network, so its one reachable target is the
  edge (`edge`). `bash test/run-tests.sh ethic` runs the read-only outside view for EH-01 and EH-13 (ports, TLS
  protocols, redirect, headers, certificate) into `test/reports/ethic/<date-time>/`; the executor copies that folder
  to the private evidence place. An interactive Kali shell serves the other scenarios (command in `test/README.md`).
- **Fail2ban during testing:** 10 refused logins in 5 minutes from one address ban it for 10 minutes (SR-AUTH-08).
  Stay within the EH-03 bound; lift a ban with
  `docker compose -f compose.yaml -f compose.cyber.yaml exec guard fail2ban-client unban --all`.
- **EH-01 baseline capture (do once, keep forever):** port/scan summary, full response headers per route,
  `robots.txt`, technology fingerprint, reachability of `/api/docs` and `/api/openapi.json`, TLS certificate details.
  This is the "before" state every finding is compared against.

## 4. Scenarios

Routes are the real ones (36 in the API on 03/12/2026, blueprint v2.0). Screens are the menu names of the app.

| EH | Objective | Route / screen | Account | Expected secure behaviour | Evidence to capture | SR | OTG · Top 10 |
|----|-----------|----------------|---------|---------------------------|---------------------|----|--------------|
| EH-01 | Map the exposed surface before testing | edge ports 80/443; headers of `/`, `/api/health`, `/api/auth/me`; `/api/docs`, `/api/openapi.json` | none | Only 80 and 443 answer; no version banners; framework docs not reachable through the edge | Kali `ethic` report folder; header dumps; screenshot of the port scan | SR-CONF-02, SR-CONF-05, SR-CONF-07, SR-AC-05 | INFO, CONFIG · A05 |
| EH-02 | Send oversized or malformed values in every form | Settings (`PATCH /api/auth/profile`), Admin › Users (`POST /api/admin/users`), Groups (`POST /api/groups`), Messages (`POST /api/conversations/{id}/messages`), report dialog | `bob`, `sample_manager`, `bobadmin` | Values outside the agreed limits get 422 with a generic message; nothing is stored half-way; other fields cannot be set (role, organisation) | Requests and responses (Burp), screenshot of each refusal | SR-VAL-01, SR-VAL-04 | INPVAL · A03, A04 |
| EH-03 | Guess one account's password, bounded to 20 attempts | Login screen (`/login`, `POST /api/auth/login`) | target `bob` | Same 401 message for every failure; 429 after 5 attempts in a minute; ban at the firewall after 10 refused logins in 5 minutes; normal service after unban | Timestamped list of attempts and answers; ban/unban proof (`fail2ban-client status whatsup-login`) | SR-AUTH-03, SR-AUTH-04, SR-AUTH-08 | AUTHN · A07 |
| EH-04 | Find out which usernames exist | Login screen; Admin › Users create form (duplicate name) | none; `bobadmin` | Login gives the same answer and similar timing for a real and an unknown username; the admin create form tells nothing about accounts of other organisations | Answer bodies and timings for 5 real and 5 unknown names | SR-AUTH-03 | AUTHN · A07 |
| EH-05 | Reuse a session cookie after it should be dead | Any page, second browser; Settings › password change; Admin › Users disable | `bob`, `bobadmin` | The copied cookie stops working after logout, after a password change and after the account is disabled | Before/after requests with the copied cookie (401) | SR-SESS-01, SR-SESS-03, SR-AUTH-05 | SESS · A07 |
| EH-06 | Check cookie flags and expiry; send a write request without the CSRF token | Raw `Set-Cookie` of `POST /api/auth/login`; any write route | `bob` | `session_token` HttpOnly + Secure, 8-hour expiry; every write request without a matching `X-CSRF-Token` gets 403 | Raw headers; one refused write per route family (auth, messages, groups, files, admin) | SR-SESS-02, SR-SESS-04, SR-SESS-05 | SESS · A01, A07 |
| EH-07 | Read data with no session at all | `GET /api/conversations`, `/api/conversations/{id}/messages`, `/api/contacts`, `/api/admin/*`, file routes | none | 401 on every protected route; only `/api/health`, `/api/auth/csrf` and the login itself work without a session | One request/answer per route | SR-AC-01 | AUTHZ · A01 |
| EH-08 | Reach objects that belong to someone else | `GET /api/conversations/{id}/messages` of the `bob`–`sample_colleague` chat; `GET /api/messages/{id}`; attachment preview/download of a conversation I am not in; `/api/admin/*`; group rename/add/remove; same objects of the second organisation | `sample_employee`, `sample_manager`, admin of the second organisation | 404 for objects outside my conversations or organisation; 403 for a role that is not allowed; group management follows the rule agreed in D7 | Requests and answers with the object ids used; screenshot of each refusal | SR-AC-02, SR-AC-03, SR-AC-04 | AUTHZ · A01 |
| EH-09 | Make text typed by one user run as code in another user's browser | Message body, display name, group name, attachment name, report reason | `bob` writes, `sample_colleague` and `bobadmin` read | Everything is shown as plain text; CSP blocks inline scripts; no pop-up, no request to another site | Screenshots from the reader's browser; devtools console (CSP reports) | SR-VAL-02, SR-FE-02, SR-FE-03 | INPVAL, CLIENT · A03 |
| EH-10 | Break the database queries with crafted input | Login fields; `limit`, `offset`, `review_status`, `event_type` parameters; path ids | `bob`, `bobadmin` | 422 or a normal answer; never a database error, a 500 with details or data from another table | Requests and answers; backend log extract for the same minutes | SR-VAL-03, SR-ERR-01 | INPVAL · A03 |
| EH-11 | Upload a file the app must refuse | Files / Messages upload (`POST /api/conversations/{id}/attachments`), Settings avatar (`POST /api/auth/avatar`) | `bob` | Wrong type or a type that does not match its name → 415; over 10 MiB (2 MiB avatar) → 413; path-like names cleaned; the EICAR antivirus test file → 422 and an audit row `malware_detected` seen by `bobadmin` | Each refused upload; screenshot of the audit row (Security audit screen) | SR-FILE-01, SR-FILE-03, SR-FILE-04, SR-FILE-05 | INPVAL, BUSLOGIC · A04 |
| EH-12 | Fetch stored files without the right to | `GET /api/users/{id}/avatar` without a session and from the second organisation; download of a confidential attachment; preview by a non-member | none, `sample_employee`, second organisation | 401 without a session; 404 across organisations and for non-members; 403 on download of a confidential file | Requests and answers with the ids used | SR-FILE-02 | AUTHZ · A01 |
| EH-13 | Audit TLS and the security headers of the edge | edge (Kali `ethic` run + browser) | none | TLS 1.2 and 1.3 only, strong ciphers; HTTP → HTTPS 301; HSTS, CSP, `nosniff`, framing and referrer headers present; certificate from the coursework CA | Kali report folder; `sslscan` output; browser certificate screenshot with fingerprint | SR-COMM-01, SR-COMM-02, SR-COMM-03, SR-CONF-01 | CONFIG, CRYPST · A02, A05 |
| EH-14 | Make the app leak error details; reach the framework docs | Malformed JSON, wrong types, a stopped database; `/api/docs` and `/api/openapi.json` through the edge | `bob` | Generic messages only (503 "Database is temporarily unavailable."), no stack trace; docs not reachable through the edge | Answers; backend log extract | SR-ERR-01, SR-ERR-02, SR-AC-05 | ERR, CONFIG · A05 |
| EH-15 | Check versions and known-vulnerable dependencies | Response headers; `pip-audit` on `src/backend/requirements.txt`; `npm audit` in `src/frontend`; image scan | none | No version banners; no known High/Critical issue left without a decision | Tool outputs with date and versions | SR-DEP-01, SR-DEP-02, SR-DEP-03 | CONFIG · A06 |
| EH-16 | Check that security events are recorded, and nothing sensitive is | Do: wrong and right login, password change, upload, report, admin change; then read Admin › Security audit and `docker compose logs backend edge` | `bob`, `bobadmin` | Each security event has an audit row with actor, time and address; no password, token or message text in any log | Screenshot of the audit list; log extract (searched for the test password and the cookie value) | SR-LOG-01, SR-LOG-02, SR-LOG-03, SR-LOG-04 | CONFIG · A09 |
| EH-17 | Live channel rules | — | — | **Not applicable:** no WebSocket in the as-built app (SR-WS-01…04 N/A). Kept so the numbering of v1 still works | — | SR-WS-01…04 | CLIENT · A01 |

Group backlog link: this table is the plan for **SH-03 (#20)** "security smoke tests against five defined scenarios"
(scenario 1 → EH-07/08, scenario 2 → EH-08, scenario 3 → EH-11/12, scenario 4 → EH-03…06, scenario 5 → EH-08/14).

Each story pair runs its rows end-to-end in one session and files the evidence the same day.

## 5. Findings workflow (feeds the risk register, story A6)

One record per finding, kept in the team's private evidence place:

```
F-nn · title
EH / SR violated · OTG category · Top 10
CVSS 3.1 vector + score (https://www.first.org/cvss/calculator/3-1)
Evidence: file(s) + date · Reproduction: steps a teammate can follow
Remediation: owner + story · Retest: pending / fixed / accepted risk
```

Only a **critical** finding blocks a story's GATE 2; everything else is filed, scored and
consolidated by A6 into the risk register and the remediation section of Artefact 3.

## 6. Out of scope

DoS/stress · brute force beyond EH-03's bound · any host other than the local Docker
stack · the GitHub repositories and their settings · third-party accounts or data · social engineering · automated
destructive exploitation (proof of concept only, never a wipe) · unmerged group branches.

## References (IEEE)

[1] OWASP Foundation, *OWASP Application Security Verification Standard v4.0.3*, 2021. [Online]. Available:
https://owasp.org/www-project-application-security-verification-standard/
[2] OWASP Foundation, *OWASP Testing Guide v4*, 2014. (PDF: `../03. Frameworks/OWASP_Testing_Guide_v4.pdf`)
[3] OWASP Foundation, *OWASP Top 10:2021*, 2021. [Online]. Available: https://owasp.org/Top10/
[4] FIRST, *Common Vulnerability Scoring System v3.1*, 2019. [Online]. Available:
https://www.first.org/cvss/calculator/3-1
