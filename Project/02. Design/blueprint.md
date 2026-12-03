# What's Up Teams — Blueprint (merged design document)

- **Status:** v2.0 "as built" — 03/12/2026 (v1 adopted 04/11/2026) · **Owner:** the group · **Drafted by:** Ambroise with Claude Code (see root `AI_USE.md`)
- **Merge note:** this document merges `overview.md` + `PRD.md` + `architecture.md` + `design-system.md` (in `archive/`). Those four files carry no further authority.
- **v2.0 changes (03/12/2026):** the blueprint now describes the application **as built** at commit `d11e941`: Evan's backend and front-end (group branch `login_branch`, merged here on 29/11/2026) plus the cyber profile (story CY). §4 lists the 36 real routes, the 9 tables, the containers, the 3 run modes and a proposed *assessed build*. Contract v0.2 is **superseded** (29/11/2026). The mock front-end is archived. §7 describes Evan's front instead of story B7.
- **Earlier versions:** v1.1 (as-built scaffold + contract v0.1), v1.2 (contract v0.2, GitHub backlog), v1.3 (one requirement source). Full text: `archive/blueprint-v1.3.md`.
- **Authority split (decision D6, accepted 03/12/2026):** `Project/` holds the method (brief, way of working, design decisions, requirements, stories, deliverables). The group's `docs/` folder holds the as-built how-to (run, database, deployment, features). This blueprint links to `docs/` for the how-to and does not copy it.

## 0. Decision encoded

| Decision | Detail |
|---|---|
| **04/11/2026 — Adopted: the balson dev model** | React + TypeScript/Vite frontend · FastAPI backend · MySQL · Docker Compose · modular monolith (auth, organisations, messaging, files, audit modules). Still true at v2.0, except WebSockets (never built, see §3) |
| **04/11/2026 — Retired: the Flask/SQLite/Jinja2 proposal** | Superseded because the team model was adopted |
| **15/11/2026 — Front built contract-first** *(superseded 29/11/2026)* | The B7 front and its mock build were written against contract v0.2. Evan then built the real backend and his own front on `login_branch`; that work replaced B7. The mock is kept in `archive/mock-frontend/` for reference only |
| **15/11/2026 — CAF 4.0 added** | NCSC CAF 4.0 stays the organisational assurance lens (tags in `../03. Frameworks/cyber_requirements.md`) |
| **22/11/2026 — One requirement source, enforced** | `../03. Frameworks/cyber_requirements.md` is the only requirement list. Every requirement is tagged `[CE:…]` `[CAF:…]` `[WSTG:OTG-…]` `[ASVS:…]` `[T10:…]` `[STRIDE:…]` |
| **29/11/2026 — Evan's application adopted** | `login_branch` (backend, front, database, seed, backend tests) merged into this repo. The real API (§4) replaces contract v0.2, which also closes the SH-01 proposal as superseded |
| **29/11/2026 — Cyber profile as an overlay** | Story CY adds `compose.cyber.yaml` on top of Evan's `compose.yaml`, which stays untouched: a TLS edge, a Linux firewall with Fail2ban, and ClamAV for uploads. A Kali container gives an outside view for the human-run ethical-hacking tests |
| **03/12/2026 — Pre-merge audit** | A full audit was run before merging into `main` and before any PR to the group repo. Its report is private (it lists unfixed weaknesses; the brief forbids public disclosure before marking). D6 is accepted; D1–D5 and D7 are still proposals |

## 1. Vision & users

**One-liner:** WhatsUp is a simple group-chat web application — a mini messaging app for small teams.

**Why this app:** its attack surface maps one-to-one onto everything the brief assesses.

| Brief test area | WhatsUp surface (as built) |
|---|---|
| Authentication & session testing | `POST /api/auth/login`, `session_token` + `csrf_token` cookies, logout, password change |
| Unauthenticated API access | 34 JSON routes under `/api/`; only health, CSRF and login are public |
| Input validation / XSS probe | chat messages, group names, display names, report reasons shown to other users |
| HTTP security headers & TLS | the edge of the cyber profile (TLS 1.2/1.3, HSTS, CSP) and Evan's runtime nginx |
| OWASP Top 10 | all the above + attachment and avatar upload, preview and reshare |

**Vision (team overview):** a corporate communication platform for organisations where confidential information is exchanged daily — financial firms, legal practices, cybersecurity consultancies. A trusted space for internal communication. The aim is to explore how organisations protect their communications against unauthorised access, insider threats and data breaches. The group overview is in [`docs/overview.md`](../../docs/overview.md).

**Three roles** (database check: `role IN ('employee', 'group_manager', 'org_admin')`):

| Role | What the built app lets them do |
|---|---|
| **Employee** | Sign in; read and send direct and group messages; upload, preview, download (non-confidential) and reshare attachments; report a message; change display name, password and avatar |
| **Group manager** | Everything an employee does + create groups, rename them and add or remove members |
| **Organisation IT admin** | Everything above + create users, change roles, disable accounts, rename the organisation, review reports and read the security audit events |

**Core protection (server-side, always):** modern password hashing · server-side sessions · CSRF token on every write · organisation isolation and participant checks · input and file validation · login throttling · protected file storage · audit logging. The cyber profile adds TLS, a firewall, Fail2ban and malware scanning.

## 2. The five security scenarios

1. **Unauthorised message access:** a user attempts to read messages from private chats or groups they do not belong to.
2. **Cross-organisation data leakage:** a user from one company manipulates API requests to access another company's conversations, users or files.
3. **Malicious attachment upload:** an attacker attempts to upload unsafe, disguised or unauthorised files and exploit file download/access controls.
4. **Account compromise and session abuse:** an attacker attempts credential stuffing, brute force or misuse of stolen sessions.
5. **Privilege escalation:** an employee tries to gain administrator permissions or access restricted user-management and audit functions.

These five scenarios are unchanged since v1. The group threat model ([`docs/security/threat-model.md`](../../docs/security/threat-model.md)) analyses them in detail.

## 3. Scope — MVP in / out

**Built (at `d11e941`):**

- Login / logout / "who am I" / password change (no self-registration: an `org_admin` creates accounts)
- Direct conversations (start one with a contact) and group conversations (create, rename, members)
- Post and read messages per conversation, newest 1–100 at a time, over REST
- Attachments: upload, list, preview, download, confidential flag, reshare to another conversation; avatar upload and removal
- Report a suspicious message; admin review of reports (open / in review / resolved)
- Admin screens: users (create, role, active/disabled), roles, organisation name, security audit events
- Docker Compose deployment; with the cyber profile, TLS at the edge on 443 with an HTTP → HTTPS redirect

**Planned in v1.x but not built:**

- **WebSockets / live updates.** Contract v0.2 and SR-WS-01…04 described them; nothing was built. Messages appear when the chat is reloaded or after sending. SR-WS rows are *Not applicable* while this stays true.
- **Self-registration** (`/api/auth/register`) and the account-approval flow it needed (SR-AC-06 is partly covered: an admin creates and disables accounts).
- **MFA** (SR-AUTH-06 stays a Gap).

**Out of scope (the graveyard — explicitly dropped):**

- Notifications, search across organisations, emojis, mobile app
- Password reset by email, account deletion
- Scale beyond the single Compose stack

**Build honest, not buggy.** We build it straightforwardly. We do **not** plant vulnerabilities and we do **not** pre-fix what we later find — remediation is a graded deliverable of the assessment report, so findings are gold, not embarrassment.

**Success criteria (updated for the real app):**

1. Two seeded users exchange messages in a shared conversation on the Docker deployment
2. Every assessed test area has something real to test
3. Anyone on the team runs it locally with one or two commands (§4 *Run modes*)

## 4. Architecture

### Components

Development and runtime baseline (`compose.yaml`):

```
[ Browser ]
    │   plain HTTP, 127.0.0.1:3000
[ frontend — nginx (runtime) or Vite dev server (development) ]
    │   serves the React build, proxies /api/ to the backend          network: app
[ backend — FastAPI, one Uvicorn worker ]
    │   auth · messaging · files · administration · reporting · audit
    ├──────────────────────────────┐                                   network: data (internal)
[ database — MySQL 8.4 ]     [ attachments volume ]
```

Cyber profile (`compose.yaml` + `compose.cyber.yaml`):

```
[ Browser / Kali container ]                                          network: outside (10.231.0.0/24)
    │   HTTP 80 → redirect · HTTPS 443 (TLS 1.2/1.3)
[ edge — nginx-unprivileged, built from the same front-end sources ]
    │   + guard in the same network namespace: nftables (only 80/443 in) + Fail2ban
    │   proxies /api/ to the backend; /api/docs and /api/openapi.json answer 404   network: app
[ backend ] ── network: scan (internal) ── [ clamav — clamd 1.4.7 ]
    │                                                                  network: data (internal)
[ database ]   [ attachments volume ]
```

In the cyber profile the front container publishes no port: the edge is the only door.

### Containers

| Service | File | Image / build | Role | SRs |
|---|---|---|---|---|
| `database` | `compose.yaml` | `infrastructure/database` (MySQL 8.4) | the data; credentials only from `.env` (`:?` guards) | SR-CONF-03 |
| `backend` | `compose.yaml` | `src/backend`, target `runtime` (Python 3.13-slim, FastAPI 0.162.0, Uvicorn 0.54.0, SQLAlchemy 2.0.55, PyMySQL 1.1.2) | the API; non-root user; `no-new-privileges` | SR-CONF-04, SR-ERR-02 |
| `frontend` | `compose.yaml` | `src/frontend`, target `runtime` (Node 22 build → `nginx-unprivileged`) | serves the React build and proxies `/api/` | SR-CONF-04 |
| `phpmyadmin` | `compose.yaml`, profile `devtools` | `phpmyadmin:5.2-apache`, `127.0.0.1:8081` | database browser, development only | SR-AC-05 |
| `dev-seed` | `compose.yaml`, profile `devtools` | `mysql:8.4`, one-shot | loads `infrastructure/database/dev/seed.sql` + the sample attachment | SR-AUTH-07 |
| `edge-init` | `compose.cyber.yaml` | `infrastructure/edge-init` (Alpine 3.22), no network | one-shot: coursework CA + edge certificate (EC P-256), shared log folder | SR-COMM-01 |
| `edge` | `compose.cyber.yaml` | `infrastructure/edge/Dockerfile` | TLS, HTTP → HTTPS redirect, HSTS and security headers, access log for Fail2ban; only service published (127.0.0.1:80/443) | SR-COMM-01…03, SR-AC-05 |
| `guard` | `compose.cyber.yaml` | `infrastructure/guard` (Alpine 3.22, nftables, Fail2ban) | inbound default-deny except TCP 80/443; bans a source after 10 failed logins in 5 minutes for 10 minutes | SR-CONF-07, SR-AUTH-08 |
| `clamav` | `compose.cyber.yaml` | `clamav/clamav:1.4.7` | scans every upload before it is stored (infected → 422 + audit event; scanner down → 503) | SR-FILE-05 |

Discipline carried from the scaffold: `.env` required (no secrets in the repo), healthchecks on containers, logs capped (`json-file`, 10 MB × 3), everything orchestrated by `docker compose`. How-to: [`docs/deployment/README.md`](../../docs/deployment/README.md) and [`docs/development/README.md`](../../docs/development/README.md); the cyber profile is explained in `test/README.md`.

### Data model (as built — 9 tables)

Schema files: `infrastructure/database/init/001_auth.sql` and `002_messaging_and_reports.sql` for a new volume; `migrations/003…004` only for volumes created before those changes; in development `app/dev_database.py` brings an older volume up to date. Details: [`docs/database/README.md`](../../docs/database/README.md). Times are Unix seconds (`BIGINT`).

| Table | Main fields | Notes | SRs |
|---|---|---|---|
| `organisations` | id, name | the tenant boundary | SR-AC-03 |
| `users` | id, username (unique, ≤32), display_name, password_hash, role, organisation_id, avatar_url, is_active | PBKDF2-SHA256, 600 000 iterations; disabled users cannot sign in | SR-AUTH-02, SR-AC-06 |
| `auth_sessions` | id, token_hash (SHA-256, unique), user_id, created_at, expires_at | server-side session, fixed 8-hour life; the cookie holds the token, the database only its hash | SR-SESS-01…04 |
| `conversations` | id, organisation_id, kind (`direct` / `group`), name, created_at | replaces v1's `Channel` | SR-AC-02/03 |
| `conversation_members` | conversation_id, user_id (both PK) | participant check on every read and write; no per-group manager column | SR-AC-02 |
| `messages` | id, conversation_id, sender_id, body (1–500), created_at | rendered as text by the front | SR-VAL-01/02 |
| `message_reports` | id, message_id, reporter_id, reason (1–500), created_at, review_status (`open` / `in_review` / `resolved`), reviewed_by_user_id, reviewed_at | one report per user per message | SR-LOG-01 |
| `stored_files` | id, conversation_id **or** owner_user_id (avatar), message_id, uploaded_by_user_id, storage_key (32 hex, server-made), original_filename, content_type, size_bytes, is_confidential, created_at | files live on the `attachments_data` volume under their storage key, never under the user's file name | SR-FILE-01…04 |
| `audit_events` | id, organisation_id, event_type, actor_user_id, source_ip, details (≤255), occurred_at | written for group, member, file, avatar, report, user, organisation, password and malware events | SR-LOG-01…04 |

The scaffold's `greetings` table is gone.

### API as built (36 routes)

34 API routes plus the FastAPI documentation (`/api/docs`, `/api/openapi.json`). All paths start with `/api`. Code: `src/backend/app/controllers/` (thin routers) → `services/` (rules) → `models/`; response shapes in `views/`. Feature guide: [`docs/application/README.md`](../../docs/application/README.md).

**Rules that apply to every route:**

- JSON in and out (uploads send the raw file body), same origin as the front through the nginx proxy — no CORS.
- **Session:** `POST /api/auth/login` sets `session_token` (`HttpOnly`, `SameSite=Lax`, `Secure` when `SESSION_COOKIE_SECURE=true`, 8 h). `GET /api/auth/csrf` sets a readable `csrf_token` cookie; the front echoes it in `X-CSRF-Token` on every write, login included. A missing or wrong token → 403 (SR-SESS-05).
- **Deny by default:** every route needs a valid session, except health, CSRF and login (SR-AC-01).
- **Organisation isolation and participants:** conversations, messages and files are looked up through the caller's organisation **and** membership; anything else answers **404** `Conversation not found.` (SR-AC-02/03).
- **Roles:** group routes need `group_manager` or `org_admin`; `/api/admin/*` needs `org_admin` → 403 otherwise (SR-AC-04).
- **Errors:** `{"detail": "<safe message>"}`; any database error → 503 `Database is temporarily unavailable.` with the trace logged server-side only (SR-ERR-01).
- **Throttling:** 5 login attempts per minute per client address (429). The cyber profile adds the Fail2ban ban at the edge (SR-AUTH-04, SR-AUTH-08).

| # | Method & path | Purpose | Access | Notes | SRs |
|---|---|---|---|---|---|
| 1 | `GET /api/health` | liveness + `SELECT 1` | public | | — |
| 2 | `GET /api/auth/csrf` | issue the CSRF cookie | public | 204 | SR-SESS-05 |
| 3 | `POST /api/auth/login` | open a session | public + CSRF, throttled | generic `Invalid username or password.`; same work for unknown users | SR-AUTH-03/04, SR-SESS-01…03 |
| 4 | `GET /api/auth/me` | who am I | session | 401 without session | SR-AC-01 |
| 5 | `PATCH /api/auth/profile` | change display name (1–100) | session + CSRF | | SR-VAL-04 |
| 6 | `POST /api/auth/password` | change password (current + new 12–128) | session + CSRF | audited `password_changed` | SR-AUTH-01 |
| 7 | `POST /api/auth/logout` | revoke the session server-side | session + CSRF | 204 | SR-AUTH-05 |
| 8 | `GET /api/contacts` | active users of my organisation | session | | SR-AC-03 |
| 9 | `GET /api/conversations` | my conversations | session | | SR-AC-02 |
| 10 | `POST /api/conversations/direct` | open (or reuse) a direct conversation | session + CSRF | contact must be active, same organisation | SR-AC-03 |
| 11 | `GET /api/groups` | my groups | session | | SR-AC-02 |
| 12 | `POST /api/groups` | create a group (name 1–100, ≤100 members) | `group_manager` / `org_admin` + CSRF | 201, audited | SR-AC-04, SR-LOG-01 |
| 13 | `PATCH /api/groups/{group_id}` | rename a group | `group_manager` / `org_admin` + CSRF | audited | SR-AC-02/04 |
| 14 | `POST /api/groups/{group_id}/members` | add members | `group_manager` / `org_admin` + CSRF | audited | SR-AC-02/04 |
| 15 | `DELETE /api/groups/{group_id}/members/{member_id}` | remove a member | `group_manager` / `org_admin` + CSRF | audited | SR-AC-02/04 |
| 16 | `GET /api/conversations/{id}/messages?limit=` | history (1–100, default 50) | participant | | SR-AC-02/03 |
| 17 | `POST /api/conversations/{id}/messages` | send (1–500 characters) | participant + CSRF | 201 | SR-VAL-01/02 |
| 18 | `GET /api/messages/{message_id}` | one message, for the report form | participant | | SR-AC-02 |
| 19 | `POST /api/messages/{message_id}/reports` | report a message (reason 1–500) | participant + CSRF | 204, audited | SR-LOG-01 |
| 20 | `GET /api/conversations/{id}/attachments` | list files | participant | | SR-AC-02 |
| 21 | `POST /api/conversations/{id}/attachments` | upload (`X-File-Name` header, `confidential` flag) | participant + CSRF | ≤10 MiB; `.txt .png .jpg .jpeg .webp .pdf`, content checked; ClamAV in the cyber profile; audited | SR-FILE-01…05 |
| 22 | `GET /api/conversations/{id}/attachments/{file_id}/preview` | show in the browser | participant | `inline` | SR-FILE-02 |
| 23 | `GET /api/conversations/{id}/attachments/{file_id}` | download | participant | confidential → 403 (preview only) | SR-FILE-02 |
| 24 | `POST /api/conversations/{id}/attachments/{file_id}/share` | reshare to another of my conversations | participant of both + CSRF | 201, audited | SR-AC-02 |
| 25 | `POST /api/auth/avatar` | upload my avatar (images, ≤2 MiB) | session + CSRF | ClamAV in the cyber profile; audited | SR-FILE-01…05 |
| 26 | `DELETE /api/auth/avatar` | remove my avatar | session + CSRF | 204, audited | — |
| 27 | `GET /api/users/{user_id}/avatar` | avatar image | session, same organisation | | SR-AC-03 |
| 28 | `GET /api/admin/users` | users of my organisation | `org_admin` | | SR-AC-04 |
| 29 | `POST /api/admin/users` | create a user (password 12–128) | `org_admin` + CSRF | 201, audited | SR-AC-06, SR-AUTH-01 |
| 30 | `PATCH /api/admin/users/{user_id}` | change role / disable | `org_admin` + CSRF | audited | SR-AC-04/06 |
| 31 | `PATCH /api/admin/organisation` | rename the organisation | `org_admin` + CSRF | audited | SR-AC-04 |
| 32 | `GET /api/admin/reports` | reported messages (filter by status, paged ≤100) | `org_admin` | | SR-LOG-01 |
| 33 | `PATCH /api/admin/reports/{report_id}` | set review status | `org_admin` + CSRF | audited | SR-LOG-01 |
| 34 | `GET /api/admin/audit-events` | security audit events (filter, paged ≤100) | `org_admin` | newest first | SR-LOG-03/04 |
| 35–36 | `GET /api/docs`, `GET /api/openapi.json` | FastAPI documentation | public in the backend | blocked (404) at the edge of the cyber profile only | SR-AC-05 |

**Compared with contract v0.2** (audit count): 13 of its 26 routes kept their method and path, 9 moved (for example group members moved from `/conversations/{id}/members` to `/groups/{id}/members`, avatars to `/auth/avatar`), 4–5 were never built (registration, WebSocket, …) and 12 are new (CSRF, password, contacts, groups, preview, reshare, organisation, report review…). The contract stays readable in `archive/blueprint-v1.3.md`.

**Open points against the requirements** (decision D7, pending): password hashing (PBKDF2 vs SR-AUTH-02), `SameSite=Lax` (SR-SESS-02/05), no idle timeout (SR-SESS-04), per-address throttling only (SR-AUTH-04), file size numbers (SR-FILE-01/02), demo accounts in the seed (SR-AUTH-07), group management checked by role (SR-AC-02) and login events in the audit log (SR-LOG-01). Each row and its status is in `../03. Frameworks/cyber_requirements.md`; details are in the private audit.

### Run modes

All modes use the same Compose project, so stop one mode (`docker compose … down`) before starting another.

| Mode | Command | What runs | Address | Use |
|---|---|---|---|---|
| **1. Development** | `npm run dev` (= `docker compose --profile devtools up --build`; `compose.override.yaml` is read automatically) | Vite dev server, Uvicorn `--reload` with sources mounted read-only, `dev_database.py`; profile `devtools` adds phpMyAdmin (127.0.0.1:8081) and the demo seed | http://127.0.0.1:3000 | coding only — no security headers from Vite, not for evidence |
| **2. Runtime baseline** | `docker compose -f compose.yaml up --build` (no override) | `runtime` images of front and backend, MySQL | http://127.0.0.1:3000 | the "before" picture of the edge (EH-01) |
| **3. Cyber profile** | `docker compose -f compose.yaml -f compose.cyber.yaml up --build --detach` | mode 2 + edge, guard, edge-init, ClamAV; front no longer published | https://127.0.0.1 (80 redirects) | the hardened build |

**Demo data (`devtools` profile):** `dev-seed` creates the organisation *Local Development* and five local accounts — `bob`, `bobadmin` (`org_admin`), `sample_employee`, `sample_colleague`, `sample_manager` — plus sample conversations and one sample attachment. They are local development data only (SR-AUTH-07, see D7).

**Tests (overlays in `test/`):** `bash test/run-tests.sh [smoke|acceptance|requirements|monkey|all]` runs on mode 2 with a test container; `bash test/run-tests.sh cyber` runs on mode 3; `bash test/run-tests.sh ethic` adds the Kali container on the `outside` network. Details in `test/README.md` and §7 *Tests*.

### Assessed build (decision D4 — PROPOSED, needs group agreement)

| Item | Proposal |
|---|---|
| Code | one pinned commit of the group repo, taken after the cyber PR is merged (hash written in the Scoping Document) |
| Compose files | `compose.yaml` + `compose.cyber.yaml`, always with `-f`, so `compose.override.yaml` is never read |
| Start | `docker compose -f compose.yaml -f compose.cyber.yaml up --build --detach` |
| Demo data | the seed is run **once** after start, without phpMyAdmin (for example `docker compose -f compose.yaml -f compose.cyber.yaml --profile devtools run --rm dev-seed` — command to confirm by a human) |
| Off | phpMyAdmin, Vite dev server, `--reload`, the mock build |
| Address | https://127.0.0.1 with the coursework CA from `edge-init` (fingerprint recorded in the Scoping Document) |
| Not in it | `npm run dev` (development only); `compose.yaml` alone is only the "before" baseline |

### Deployment (feeds Artefact 1)

The Scoping Document records the assessed build above: commit, start command, the containers and networks of the cyber profile, the CA fingerprint and the demo accounts. The group's deployment checklist ([`docs/deployment/README.md`](../../docs/deployment/README.md)) gives the production-style assumptions.

## 5. Attack surface preview (input to the threat model)

| Surface | Trust boundary | Obvious STRIDE candidates |
|---|---|---|
| Login, session and CSRF cookies | browser ↔ edge ↔ backend | Spoofing, session hijack, brute force |
| `/api/*` routes (34) | unauthenticated or low-role client ↔ app | Information disclosure, elevation |
| Message body, names, report reasons | user input → other users' browsers | Tampering, XSS |
| Attachment and avatar upload, preview, download, reshare | user file → server storage → other users | Malicious upload, path traversal, data leak of confidential files |
| Group management | group manager ↔ groups of the organisation | Elevation (who may change which group) |
| Admin routes (users, roles, organisation, audit, reports) | `org_admin` ↔ everyone else | Elevation, repudiation |
| Cross-organisation boundary | tenant ↔ tenant data | Information disclosure (scenario 2) |
| Audit-log integrity | app ↔ `audit_events` table | Repudiation, tampering |
| Edge, firewall, Fail2ban, ClamAV (cyber profile) | outside network ↔ edge ↔ backend | Weak TLS, missing headers, denial of service, scanner bypass |
| Seeded demo accounts and development tools | developer laptop ↔ assessed build | Default credentials, exposed admin tools |

The master threat model is the group's [`docs/security/threat-model.md`](../../docs/security/threat-model.md) (PASTA + STRIDE + DREAD). It still analyses an earlier commit and must be re-based on the assessed build, with SR ids added; `../05. Deliverables/Threat-model.md` then points to it at a pinned commit.

**Testing approach:** OWASP Testing Guide v4 (the edition held in `../03. Frameworks/`, IDs `OTG-…`) + relevant NCSC guidance; recon → enumeration → targeted testing → remediation → retest, on the authorised local stack only; humans run the assessment tests and keep the evidence.

## 6. Design system (as built)

**Principle: readable beats beautiful.** Every screen ends up in a screenshot as assessment evidence — clean and legible wins marks; decoration wins nothing.

**Tokens (Evan's `src/frontend/src/styles/global.css`):** primary blue `#0052cc` (hover `#0041a3`) · secondary green `#008a36` · sidebar and header navy `#0b1f35` · background `#f4f7fb` · surface `#ffffff` · text `#101828` / `#475569` / muted `#64748b` · border `#d6dfe9` · success, warning and danger pairs (text + background).

**Open point for the group:** v1.2 chose Roehampton green `#00A06E` as the brand colour, and `docs/overview.md` still names the team orange `#E36E04`. The built front uses the blue above. One brand colour should be agreed and written here.

**Components (`src/frontend/src/components/`):** Button · TextField · Card · Badge · Notice · Link · PageHeader · AdminTabs · AttachmentDialogs (preview + upload).

**Screens:** Login · Messages (chats) · Files · Contacts · Groups · Reporting · Account settings · Admin: Users, Roles, Organisation, Security audit · Access denied · Page not found. A side navigation with an *Administration* section for `org_admin`, a skip link to the content.

## 7. Front-end design (as built)

Code: `src/frontend/` (Evan, group branch `login_branch`). The B7 front and its mock are archived (`archive/mock-frontend/`, story `../04. Stories/archive/B7-front-end-screens.md`).

### Stack and constraints

React 19.3.1 + TypeScript 7.0.2 (strict) + Vite 8.3.5. No router or data library: routing, forms and data loading use React itself. CSS Modules with the §6 tokens. No inline script and no HTML sinks, so the strict CSP of the edge holds (SR-FE-02).

### Structure

| Folder | Content |
|---|---|
| `app/` | `App.tsx` (route table + UX guard) · `AppShell.tsx` (header, navigation, account menu) · `screens/<screen>/` |
| `components/` | the design system of §6 |
| `features/auth/` | `AuthContext.tsx` (who is signed in) |
| `hooks/` | `useApi` · `useRoute` (history router, internal paths only) |
| `services/` | `httpClient.ts` (fetch, `same-origin` credentials, CSRF header, 10 s timeout) · `parsers.ts` (runtime shape checks of every response) · `liveApi.ts` · `apiError.ts` (safe messages) |
| `types/` · `utils/` | API types · `guards.ts` (runtime checks, same-origin relative links only) · `format.ts` |

### Routes and screens

| Path | Screen | Access (UX guard — the API decides) |
|---|---|---|
| `/login` | Sign in | signed out only |
| `/`, `/chats`, `/chat/…` | Messages: conversation list, history, composer, attachments | signed in |
| `/files` | Files of my conversations: upload, preview, download, reshare | signed in |
| `/contacts` | Colleagues; start a direct conversation | signed in |
| `/groups` | Groups and members (create, rename, add, remove for managers) | signed in |
| `/reporting` | Report a message | signed in |
| `/settings`, `/account` | Display name, password, avatar | signed in |
| `/admin/users`, `/admin/roles`, `/admin/organisation`, `/admin/audit` (`/audit`) | Administration | `org_admin` |
| `/403`, `/404`, unknown | Access denied, Page not found | public |

### Session and state

- The session is the backend's `HttpOnly` cookie. The front never reads or stores a token and uses no web storage (SR-FE-01).
- At start-up `GET /api/auth/me` tells the front who is signed in; a 401 sends the user to `/login`.
- No live connection: data is re-read after each action. There is no WebSocket and no polling.

### Security controls on the front (and their limits)

| Control | Where | SR |
|---|---|---|
| Text-only rendering (no `dangerouslySetInnerHTML`, no `innerHTML`) | React text nodes | SR-VAL-02, SR-FE-03 |
| Responses checked at run time; links and images kept only as same-origin relative paths | `services/parsers.ts`, `utils/guards.ts` | SR-FE-03 |
| CSRF header on writes; `same-origin` credentials; 10 s timeout | `services/httpClient.ts` | SR-SESS-05, SR-FE-05 |
| Safe error messages only | `services/apiError.ts` | SR-ERR-01, SR-FE-05 |
| Navigation accepts internal paths only (no `//`, no open redirect) | `hooks/useRoute.ts` | SR-FE-04 |
| Route guard, hidden Administration links, upload pre-checks | `App.tsx`, screens | **UX only** — the server enforces SR-AC, SR-VAL and SR-FILE |

Every control above is a requirement of `../03. Frameworks/cyber_requirements.md`. The coding rules CR-01…CR-20 are checked by the requirement tests and, for Claude Code only, by the hooks in `.claude/hooks/`.

### Tests

`test/` at the repository root (pytest + Playwright Chromium, run in Docker) and `src/backend/tests/`. Statuses are the development runs of 29/11/2026; assessment evidence is run and kept by a human.

| Layer | Folder | Proves | Status |
|---|---|---|---|
| Backend unit | `src/backend/tests/` | Evan's 34 tests (auth, messaging, dev database) + 6 for the malware scanner | running; not yet called by `run-tests.sh` |
| Smoke | `test/smoke/` | the stack is up and wired; `test_smoke_cyber.py` for the cyber profile | running |
| Acceptance | `test/acceptance/` | backlog behaviour (`test_fe02_login.py`, `test_acceptance_live.py`) and story CY (`test_cy01…03`) | CY running; FE-02 red since the new login screen (locator fix proposed) |
| Requirement | `test/requirement_tests/` | code, configuration and build respect `cyber_requirements.md` | running (reads this `Project/` folder) |
| Monkey | `test/monkey_tests/` | seeded random use never breaks the UI; `test_monkey_cyber.py` for the edge | UI walk does not sign in yet → SR-FE-07 *Partial* |
| Cyber | `bash test/run-tests.sh cyber` | firewall, TLS, Fail2ban and ClamAV with probe evidence in `test/reports/cyber/` | running (29 tests) |
| Ethic cyber | `test/ethic_cyber_tests/` | outside view of the edge from a Kali container (`check-edge.sh`: read-only scans) | helper ready; the ethical-hacking tests themselves are human-run (`../04. Stories/Ethical-Hacking-scenario.md`) |

## 8. Sprint 1 checklist

Kept as written in v1 for the record; progress is tracked in `../01. Way_of_working/`.

- [ ] Confirm project objective, target organisations and user roles.
- [ ] Agree MVP functionality, out-of-scope features and success criteria.
- [ ] Create and approve the one-page scope document.
- [ ] Draw system data flows and trust boundaries.
- [ ] Document and rank all five security scenarios using STRIDE.
- [ ] Define at least one mitigation and test for each scenario.
- [ ] Sketch login, chat and admin wireframes.
- [ ] Define core database entities and API boundaries.
- [ ] Assign pair-programming responsibilities and set up the repository/backlog.
- [ ] Review and approve the two-page threat model and test checklist.

## 9. Traceability

- **Oracle:** `../03. Frameworks/cyber_requirements.md` is the oracle for every test in `../04. Stories/Ethical-Hacking-scenario.md` — each attack expects an SR to hold; a breach is a CVSS-scored finding, a pass confirms a control. This blueprint is the Q1 input (*what we build*) that those SRs govern. The SR ids in the tables of §4 and §7 link each route, table and container to its requirements.
- **Frameworks:** every requirement carries its tags — `[CE:FW|SC|SUM|UAC|MP]` Cyber Essentials v3.3, `[CAF:…]` CAF 4.0 contributing outcomes, `[WSTG:OTG-…]` the OWASP Testing Guide v4 test that verifies it, `[ASVS:…]`, `[T10:…]`, `[STRIDE:…]`. Grep a tag to see what one framework asks.
- **Stories (as built):** `B0-back-office-scaffold-retro.md` (the scaffold) · the retro stories written from Evan's code, tests and guides — B1a authentication and sessions · B1b organisation isolation and roles · B2a conversations and messages · B2b attachments and avatars · B3a groups and membership · B3b organisation administration · B3c reporting and audit · B4a database, seed and devtools · `CY-cyber-hardening.md` (the cyber profile) · B7 archived (superseded 29/11/2026).
- **Group backlog (GitHub):** B1a/B1b = BE-02 #5, BE-03 #6, BE-04 #8 · B2a/B2b = BE-05 #9, BE-07 #13 (BE-06 #11 WebSocket not built) · B3a/B3b/B3c = BE-08 #15, BE-09 #17 · front FE-02…FE-07 (#7, #10, #12, #14, #16, #18) delivered by Evan's front · SH-01 #4 superseded by §4 *API as built*. Issue states on GitHub were not checked for this version.
- **Group documents (D6):** how-to and as-built detail stay in `docs/` — [`application`](../../docs/application/README.md), [`database`](../../docs/database/README.md), [`development`](../../docs/development/README.md), [`deployment`](../../docs/deployment/README.md), [`security/threat-model.md`](../../docs/security/threat-model.md).
- **Artefacts:** this blueprint feeds Artefact 1 (Scoping Document — vision, scope, architecture, assessed build, deployment evidence), Artefact 2 (Threat Model — attack surface of §5), Artefact 3 (Security Assessment Report — the routes and containers tested against the SRs) and Artefact 4 (Reflection — decisions recorded in §0).
