# B4a — Database, seed and devtools (retro-documentation)

| Field | Value |
|---|---|
| **ID** | B4a (build phase, written after the fact) · group backlog **BE-02 #5** (schema) and part of **SH-05 #22** (deployment); link taken from contract v0.2, to confirm with the group |
| **Built by** | GitHub user `Productivity-Square` (Evan's account): `8380a30`, `b6f552f`, `7696447` (26/11/2026) and `1648637` (27/11/2026) · messaging tables first added by `AP-EAGLE-EU`, `823a39b` (26/11/2026) · missing sample file restored by story CY (personal repo, `d20ad3c`, 29/11/2026) |
| **Source** | Group repo `jackoturner/WhatsUpTeam_Coursework`, branch `login_branch` (`fb65042`), proposed to `main` as PR #28, not merged on 03/12/2026 |
| **Our copy** | Merged into the personal repo on 29/11/2026 (`9ef727a`); the code is the same on both sides, plus `d20ad3c` |
| **Status** | done (retro, written 03/12/2026) · this file changes no code |
| **Retro written by** | Ambroise, with Claude Code (see `AI_USE.md`, 03/12/2026) |

**Why a retro story.** The demo accounts, the seed and the admin tools decide what an assessor
finds when they start the app. Fixed demo passwords are fine for development and wrong for an
assessed build, so the method must say which parts run where.

## 1. What was built

- **Database:** MySQL 8.4, own image (`infrastructure/database/`). Nine tables: `organisations`,
  `users`, `auth_sessions` (`init/001_auth.sql`), `conversations`, `conversation_members`,
  `messages`, `message_reports`, `audit_events`, `stored_files` (`init/002_messaging_and_reports.sql`).
  Init scripts only run on a **new** data volume.
- **Upgrades:** `migrations/003_reporting_and_file_storage.sql` and `004_message_attachments.sql`
  for volumes created before 27/11/2026. In development, `app/dev_database.py` runs before the API
  starts, adds what is missing and keeps the rows (development target only).
- **Networks and volumes:** `data` is internal (database only reachable by the backend and the
  tools); `mysql_data` and `attachments_data` are named volumes, never in Git.
- **Configuration:** `.env` is created from `.env.example`; Compose refuses to start without the
  database credentials (`:?` guards); `.env` is git-ignored.
- **`devtools` profile** (only when asked for, e.g. `npm run dev`):
  - **phpMyAdmin 5.2**, published on `127.0.0.1:8081` only.
  - **`dev-seed`**: runs `dev/seed.sql` once the API is healthy and copies the sample
    attachment into the attachments volume. Safe to run again.
- **Seed content:** one organisation ("Local Development"), five demo accounts, two groups
  ("Sample Project Team", "Sample Security Review"), one direct chat, messages, one report,
  audit rows and one confidential sample attachment.

| Demo account | Role |
|---|---|
| `bob` | Employee |
| `sample_employee` | Employee |
| `sample_colleague` | Employee |
| `sample_manager` | Group manager |
| `bobadmin` | Organisation administrator |

All demo accounts share the local development password written in `docs/database/README.md`.
They are local test data, never real accounts.

## 2. Acceptance criteria as built (one test each)

- [x] AC1 The development upgrade adds the attachment and report columns without losing rows → `src/backend/tests/test_dev_database.py`
- [x] AC2 The stack starts and the backend is healthy through the proxy → `test/smoke/test_smoke_stack.py` (8 tests)
- [x] AC3 The seed loads the demo accounts → used by the cyber tests since 29/11/2026 (`bash test/run-tests.sh cyber` runs `dev-seed`)
- [ ] AC4 The seed works on `login_branch` → **failed** there: `dev/sample-attachment.txt` was missing. Restored in the
      personal repo (`d20ad3c`); to be offered to the group.

## 3. Security view against our SRs

| SR | State | Evidence |
|---|---|---|
| SR-AUTH-07 no default accounts | Deviation | Five fixed-password demo accounts exist whenever the seed runs; the assessed build must say if it runs (D4, D7) |
| SR-CONF-03 no secrets in Git | Met | `.env` ignored, `:?` guards; only example values are tracked |
| SR-CONF-05 exposed services | Partial | phpMyAdmin only in `devtools` and only on `127.0.0.1`; the assessed build should run without it (D4) |
| SR-VAL-03 parameterised queries | Partial | The development upgrader builds an `ALTER TABLE` statement with an f-string; the names come from the code, not from users (CR-06 known gap, development only) |
| ORG-04 backup | Gap | The guide says to back up both volumes together, but there is no procedure yet |

## 4. Open points for the group

1. Add `sample-attachment.txt` to the group branch (fix ready in the personal repo).
2. Make the "apply once to older volumes" note of migrations 003 and 004 clearer: init script 002 already
   creates the same tables on a new volume.
3. Write a one-off procedure to create the first administrator without the demo seed (see B3b).
4. Decide the assessed build (D4): which Compose files, seed once or not, phpMyAdmin off.
5. `npm run stop` leaves the `devtools` containers running; say how to stop everything in
   `docs/development/README.md`.
