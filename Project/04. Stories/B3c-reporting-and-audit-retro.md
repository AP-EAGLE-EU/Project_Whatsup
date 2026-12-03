# B3c — Reporting and audit (retro-documentation)

| Field | Value |
|---|---|
| **ID** | B3c (build phase, written after the fact) · group backlog **BE-09 #17** (reports and audit) with **FE-07 #18**; link taken from contract v0.2, to confirm with the group |
| **Built by** | First version (report a message, audit table, admin list): `AP-EAGLE-EU`, `823a39b` (26/11/2026) · review status, pagination and filters: GitHub user `Productivity-Square` (Evan's account), `1648637` (27/11/2026) |
| **Source** | Group repo `jackoturner/WhatsUpTeam_Coursework`, branch `login_branch` (`fb65042`), proposed to `main` as PR #28, not merged on 03/12/2026 |
| **Our copy** | Merged into the personal repo on 29/11/2026 (`9ef727a`); the code is the same on both sides |
| **Status** | done (retro, written 03/12/2026) · this file changes no code |
| **Retro written by** | Ambroise, with Claude Code (see `AI_USE.md`, 03/12/2026) |

**Why a retro story.** The brief asks for suspicious content to be reported and for security
events to be traceable. The audit log is also what the assessment will use as evidence, so its
content and its limits must be clear.

## 1. What was built

| Route | What it does |
|---|---|
| `GET /api/messages/{id}` | Open a message to report it (members only); shows any e-mail domain it contains |
| `POST /api/messages/{id}/reports` | Report a message (reason 1–500); once per user and message (409 the second time) |
| `GET /api/admin/reports?limit=&offset=&review_status=` | Reports of my organisation, newest first (max 100 per page) |
| `PATCH /api/admin/reports/{id}` | Set `open`, `in_review` or `resolved`; records who reviewed and when |
| `GET /api/admin/audit-events?limit=&offset=&event_type=` | Audit events of my organisation, newest first |

- **Audit table** `audit_events`: organisation, event type, actor, source address, short details
  (255 characters max) and time. A row is written in the same transaction as the action, so an
  action and its audit row are saved together or not at all.
- **The report's audit row never contains the reported text**, only the message id.
- **15 event types** in the code on 03/12/2026: `password_changed`, `group_created`,
  `group_renamed`, `group_members_added`, `group_member_removed`, `message_reported`,
  `message_report_reviewed`, `user_created`, `user_updated`, `organisation_updated`,
  `attachment_uploaded`, `attachment_reshared`, `avatar_uploaded`, `avatar_removed` and, since
  story CY, `malware_detected`.
- **Front end:** `ReportingScreen` (admin review) and `AuditScreen` (`/admin/audit`, "Security audit").

## 2. Acceptance criteria as built (one test each)

All tests are in `src/backend/tests/test_messaging.py`.

- [x] AC1 A report is stored and audited without the message text → `test_report_is_stored_and_audited_without_the_message_text`
- [x] AC2 A non-member can neither read nor report a message → `test_non_members_cannot_read_or_report_a_message`
- [x] AC3 Only organisation admins list reports and audit events → `test_only_org_admins_can_list_reports_and_audit_events`
- [x] AC4 An admin sees reports and audit events of their own organisation only → `test_admin_sees_reports_and_audit_events_for_their_organisation_only`
- [x] AC5 Report and audit lists are organisation-scoped and paginated → `test_report_and_audit_lists_are_tenant_scoped_and_paginated`
- [x] AC6 An admin can change a report's status only in their organisation → `test_admin_can_update_report_review_status_only_in_their_organisation`

## 3. Security view against our SRs

| SR | State | Evidence |
|---|---|---|
| SR-LOG-01 security events | Partial | 15 actions are audited; some security events are not yet. Details in the private audit |
| SR-LOG-02 nothing sensitive in logs | Partial | Audit rows hold no message text or secrets; one logging setting to review. Details in the private audit |
| SR-LOG-03 retention | Partial | The audit table lives in the MySQL volume; container logs are lost on `docker compose down` |
| SR-LOG-04 log protection | Partial | Only `org_admin` can read the audit log; how the rows themselves are protected is open. Details in the private audit |

## 4. Open points for the group

1. Agree the list of security events that must be audited (SR-LOG-01) and add the missing ones.
2. Decide how long logs are kept and where (SR-LOG-03), and say it in `docs/deployment/README.md`.
3. Review the two logging points of the private audit (section 3.1) before the assessment.
