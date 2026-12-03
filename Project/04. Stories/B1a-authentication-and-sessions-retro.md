# B1a — Authentication and sessions (retro-documentation)

| Field | Value |
|---|---|
| **ID** | B1a (build phase, written after the fact) · group backlog **BE-03 #6** (sign-in) and **FE-02 #7** (login screen); link taken from contract v0.2, to confirm with the group |
| **Built by** | Backend: GitHub user `Productivity-Square` (Evan's account), `8380a30` (26/11/2026) and `1648637` (27/11/2026) · Login screen and protected routes: `AP-EAGLE-EU`, `ada4355` (26/11/2026) |
| **Source** | Group repo `jackoturner/WhatsUpTeam_Coursework`, branch `login_branch` (`fb65042`), proposed to `main` as PR #28, not merged on 03/12/2026 |
| **Our copy** | Merged into the personal repo on 29/11/2026 (`9ef727a`); the code is the same on both sides |
| **Status** | done (retro, written 03/12/2026) · this file changes no code |
| **Retro written by** | Ambroise, with Claude Code (see `AI_USE.md`, 03/12/2026) |

**Why a retro story.** Sign-in was built on the group branch without a story file. The method
needs one so that the threat model and the requirement statuses start from what really exists.
It also replaces the B1 line of `B0-back-office-scaffold-retro.md` §4, which was a plan.

## 1. What was built

| Route | What it does |
|---|---|
| `GET /api/auth/csrf` | Sets the `csrf_token` cookie (204) |
| `POST /api/auth/login` | Checks the password, opens a session, sets the `session_token` cookie |
| `GET /api/auth/me` | Returns the signed-in user, or 401 |
| `PATCH /api/auth/profile` | Changes the display name (1–100 characters) |
| `POST /api/auth/password` | Changes the password: current one required, new one 12–128 characters and different |
| `POST /api/auth/logout` | Deletes the session on the server and clears both cookies |

- **Passwords:** PBKDF2-HMAC-SHA256, 600 000 iterations, 16-byte random salt, constant-time
  compare (`services/auth.py`). An unknown username is checked against a dummy hash, so both
  cases take about the same time and give the same 401 message.
- **Sessions:** a random 32-byte token in an HttpOnly cookie. Only its SHA-256 hash is stored, in
  the `auth_sessions` table. Fixed expiry after 8 hours. The `Secure` flag comes from
  `SESSION_COOKIE_SECURE` (off on the plain-HTTP development stack, on in the cyber profile).
- **CSRF:** double-submit token. Every route that changes data needs the `X-CSRF-Token` header
  to match the `csrf_token` cookie, or it answers 403.
- **Brute force:** at most 5 login attempts per minute per client address, counted in the
  backend's memory (as `docs/application/README.md` says).
- **Password change:** audited (`password_changed`) and it signs the user out everywhere.
- **Front end:** login screen (`/login`), an auth context, protected routes and the Settings
  screen. The route guards only shape the UI; the API makes every decision.

## 2. Acceptance criteria as built (one test each)

All backend tests are in `src/backend/tests/test_auth.py` (SQLite in memory).

- [x] AC1 Passwords are stored only as adaptive hashes → `test_password_hash_is_adaptive_and_verifies_without_storing_plaintext`
- [x] AC2 A good login sets a secure session and `/me` returns the user → `test_login_sets_secure_session_and_authenticated_user_is_retrievable`
- [x] AC3 Wrong username and wrong password get the same answer → `test_invalid_credentials_have_the_same_safe_response`
- [x] AC4 No session means 401 → `test_unauthenticated_user_is_rejected`; live: `test/acceptance/test_acceptance_live.py`, `test/smoke/test_smoke_stack.py::test_unauthenticated_auth_endpoint_rejects_access`
- [x] AC5 Login needs the CSRF token → `test_login_requires_csrf_token`
- [x] AC6 Logout deletes the server session and clears the cookies → `test_logout_revokes_database_session_and_clears_cookies`
- [x] AC7 A user can change their display name → `test_authenticated_user_can_update_their_display_name`
- [x] AC8 A password change needs the current password and ends all sessions → `test_password_change_requires_current_password_and_revokes_sessions`, `test_password_change_rejects_wrong_current_and_weak_or_reused_password`
- [x] AC9 An expired session is refused and removed → `test_expired_session_is_rejected_and_removed`
- [x] AC10 Login attempts are rate limited → `test_login_attempts_are_rate_limited`
- [ ] AC11 The login screen talks to the live API → `test/acceptance/test_fe02_login.py`. **Red since 27/11/2026**: the
      login screen was redesigned and the test no longer finds the password field. The test needs updating, not the app.

## 3. Security view against our SRs

Statuses as judged on 03/12/2026 (see `../03. Frameworks/cyber_requirements.md`). Read-only review: code and
development test runs, not assessment evidence.

| SR | State | Evidence |
|---|---|---|
| SR-AUTH-01 password length | Met | 12–128 characters enforced by the backend |
| SR-AUTH-02 password hashing | Deviation | PBKDF2-SHA256 600k is sound but is not in the SR's list; group decision pending (D7) |
| SR-AUTH-03 generic failure | Met | One 401 message and a dummy hash for unknown users |
| SR-AUTH-04 brute-force limit | Partial | Per client address only; a per-account limit is a group decision (D7). The cyber profile adds Fail2ban (story CY) |
| SR-AUTH-05 logout | Met | Session row deleted on the server |
| SR-AUTH-06 MFA | Gap | Not built |
| SR-SESS-01 token | Met | 256-bit random token, only its hash stored |
| SR-SESS-02 cookie flags | Deviation | HttpOnly, Secure behind the edge, but `SameSite=Lax` (D7) |
| SR-SESS-03 rotation | Met | New token at each login; removed on logout, password change and account disable |
| SR-SESS-04 expiry | Partial | Fixed 8-hour expiry, no idle timeout (D7) |
| SR-SESS-05 CSRF | Deviation | Double-submit token on every write route; `Lax` instead of `Strict` |
| SR-LOG-01 security events | Partial | Password changes are audited; not every sign-in event yet. Details in the private audit |

## 4. Open points for the group

1. Update the FE-02 test so it finds the password field again (AC11).
2. Agree the D7 choices: hashing algorithm, `SameSite`, idle timeout, per-account limit.
3. Decide which sign-in events go into the audit log (SR-LOG-01). Details in the private audit, section 3.1.
