# B1b — Organisation isolation and roles (retro-documentation)

| Field | Value |
|---|---|
| **ID** | B1b (build phase, written after the fact) · group backlog **BE-02 #5** (data model) and **BE-04 #8** (isolation); link taken from contract v0.2, to confirm with the group |
| **Built by** | GitHub user `Productivity-Square` (Evan's account), `8380a30` (26/11/2026) and `1648637` (27/11/2026) · membership check first added with the chat code by `AP-EAGLE-EU`, `823a39b` (26/11/2026) |
| **Source** | Group repo `jackoturner/WhatsUpTeam_Coursework`, branch `login_branch` (`fb65042`), proposed to `main` as PR #28, not merged on 03/12/2026 |
| **Our copy** | Merged into the personal repo on 29/11/2026 (`9ef727a`); the code is the same on both sides |
| **Status** | done (retro, written 03/12/2026) · this file changes no code |
| **Retro written by** | Ambroise, with Claude Code (see `AI_USE.md`, 03/12/2026) |

**Why a retro story.** Organisation isolation is the main security promise of the brief: one
company must never see another company's data. It is spread over every service, so it needs its
own story to be tested on purpose.

## 1. What was built

- **One organisation per user.** `users.organisation_id` points to `organisations` (delete is
  restricted). The organisation always comes from the session, never from the request body.
- **Three roles:** `employee`, `group_manager`, `org_admin`. The database has a check constraint
  and the API models only accept these three values.
- **Shared checks** in `src/backend/app/services/access.py`:
  - `require_conversation_member`: the conversation must be in the caller's organisation **and**
    the caller must be a member; otherwise 404, exactly like a missing one.
  - `require_org_admin`: 403 for anyone who is not `org_admin`.
  - `require_group_manager`: 403 unless the role is `group_manager` or `org_admin`.
- **Every query is scoped** by `organisation_id`: contacts, conversations, groups, admin users,
  reports, audit events and avatars.
- **Contacts** only list active users of the same organisation.
- **Front end:** the menu and the route guards hide what a role cannot use, and `/403` shows an
  "access denied" screen. These are UX only: the API decides.

## 2. Acceptance criteria as built (one test each)

All tests are in `src/backend/tests/test_messaging.py` unless stated.

- [x] AC1 A user only sees conversations of their own organisation → `test_members_list_only_conversations_in_their_organisation`
- [x] AC2 Contacts are active users of the same organisation → `test_contacts_only_include_active_users_in_the_callers_organisation`
- [x] AC3 A non-member gets 404 for a conversation's messages → `test_non_members_get_not_found_for_conversation_messages`
- [x] AC4 A non-member can neither read nor report a message → `test_non_members_cannot_read_or_report_a_message`
- [x] AC5 Requests without a session are refused → `test_unauthenticated_requests_are_rejected`
- [x] AC6 Only organisation admins reach reports and audit events → `test_only_org_admins_can_list_reports_and_audit_events`
- [x] AC7 Admin user management stays inside the admin's organisation → `test_admin_user_management_is_tenant_scoped_and_prevents_lockout`
- [x] AC8 Avatars are read inside the same organisation only → `test_avatar_upload_and_reads_are_same_organisation_only`

The seed creates **one** organisation only. So the cross-organisation cases above are proved by
unit tests; they cannot be shown on the live stack until a second organisation is added (see
`Ethical-Hacking-scenario.md`, EH-08).

## 3. Security view against our SRs

| SR | State | Evidence |
|---|---|---|
| SR-AC-01 deny by default | Partial | The greeting route is gone and every handler checks the session, but there is no app-wide deny-by-default layer |
| SR-AC-02 membership | Partial | Membership is checked for conversations, messages and files. One group-management rule needs a group decision (see B3a); details in the private audit |
| SR-AC-03 organisation isolation | Partial | Organisation-scoped queries and 404s; two small points in the private audit |
| SR-AC-04 server-side checks | Met | All checks are in the backend; front guards are UX only |
| SR-AC-07 admin separation | Partial | The `org_admin` role exists; the seeded admin is also a chat user |
| SR-FE-04 guards are UX only | Met | Documented in the code and in `docs/application/README.md` |

## 4. Open points for the group

1. Seed a second organisation for testing, so isolation can be shown live and not only in unit tests.
2. Agree the group-management rule (D7) and add a test for it (B3a).
3. Decide whether an app-wide "deny by default" dependency is worth it, or keep the per-handler checks
   and say so in the threat model.
