# B3b — Organisation administration (retro-documentation)

| Field | Value |
|---|---|
| **ID** | B3b (build phase, written after the fact) · group backlog **BE-08 #15** (admin user management) with **FE-07 #18**; link taken from contract v0.2, to confirm with the group |
| **Built by** | GitHub user `Productivity-Square` (Evan's account), `1648637` (27/11/2026) |
| **Source** | Group repo `jackoturner/WhatsUpTeam_Coursework`, branch `login_branch` (`fb65042`), proposed to `main` as PR #28, not merged on 03/12/2026 |
| **Our copy** | Merged into the personal repo on 29/11/2026 (`9ef727a`); the code is the same on both sides |
| **Status** | done (retro, written 03/12/2026) · this file changes no code |
| **Retro written by** | Ambroise, with Claude Code (see `AI_USE.md`, 03/12/2026) |

**Why a retro story.** There is no self-registration in the as-built app: accounts only come from
an organisation administrator. That changes the attack surface the method planned (no register
page), so it needs its own story.

## 1. What was built

| Route | What it does |
|---|---|
| `GET /api/admin/users` | Users of my organisation |
| `POST /api/admin/users` | Create a user (username 1–32, display name 1–100, password 12–128, role) |
| `PATCH /api/admin/users/{id}` | Change a role or enable/disable an account |
| `PATCH /api/admin/organisation` | Rename the organisation |

- Every route needs `org_admin` (403 otherwise) and only reaches the admin's own organisation (404).
- A username already in use gets 409.
- The last active administrator cannot be demoted or disabled (409), so an organisation can
  never lock itself out.
- Disabling an account deletes all its sessions at once.
- Audited: `user_created`, `user_updated`, `organisation_updated`.
- **Front end:** Admin screens `Users`, `Roles` and `Organisation` (`/admin/users`, `/admin/roles`,
  `/admin/organisation`), shown only to `org_admin`.

## 2. Acceptance criteria as built (one test each)

- [x] AC1 User management stays in the admin's organisation, an employee cannot give themselves the admin role, and the last admin is protected → `test_admin_user_management_is_tenant_scoped_and_prevents_lockout` (`src/backend/tests/test_messaging.py`)
- [x] AC2 Only organisation admins reach the admin data → `test_only_org_admins_can_list_reports_and_audit_events` (same rule, `require_org_admin`)
- [ ] AC3 A disabled account is signed out at once → the code does it (`services/administration.py`), but **no test yet**

## 3. Security view against our SRs

| SR | State | Evidence |
|---|---|---|
| SR-AC-06 account approval and disable | Met | No self-registration; admins create and disable accounts |
| SR-AC-04 server-side checks | Met | `require_org_admin` in every admin service |
| SR-AC-07 admin separation | Partial | The admin role exists; the seeded admin is also a normal chat user |
| SR-AUTH-01 password length | Met | 12–128 characters for admin-created accounts too |
| SR-SESS-03 sessions end | Met | Disable deletes the sessions (in code; test missing, AC3) |
| SR-LOG-01 security events | Met for this feature | All three admin actions write an audit row |

## 4. Open points for the group

1. There is no way to create the **first** administrator outside the development seed (B4a). A deployed
   instance needs a documented, one-off procedure.
2. Decide whether an admin should have a separate admin-only account (SR-AC-07).
3. Add the missing test for AC3 (disable → the user's open sessions stop working).
