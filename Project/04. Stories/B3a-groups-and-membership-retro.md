# B3a — Groups and membership (retro-documentation)

| Field | Value |
|---|---|
| **ID** | B3a (build phase, written after the fact) · group backlog **BE-08 #15** (group management) with **FE-06 #16**; link taken from contract v0.2, to confirm with the group |
| **Built by** | GitHub user `Productivity-Square` (Evan's account), `1648637` (27/11/2026) |
| **Source** | Group repo `jackoturner/WhatsUpTeam_Coursework`, branch `login_branch` (`fb65042`), proposed to `main` as PR #28, not merged on 03/12/2026 |
| **Our copy** | Merged into the personal repo on 29/11/2026 (`9ef727a`); the code is the same on both sides |
| **Status** | done (retro, written 03/12/2026) · this file changes no code |
| **Retro written by** | Ambroise, with Claude Code (see `AI_USE.md`, 03/12/2026) |

**Why a retro story.** The brief asks for group managers who can control group membership. Who
may manage *which* group is an access-control rule, so it must be written down and tested.

## 1. What was built

| Route | What it does |
|---|---|
| `GET /api/groups` | Groups I belong to, with their members and a `can_manage` flag for the UI |
| `POST /api/groups` | Create a group (name 1–100, up to 100 members); the creator is added |
| `PATCH /api/groups/{id}` | Rename a group |
| `POST /api/groups/{id}/members` | Add members (same organisation, active users only) |
| `DELETE /api/groups/{id}/members/{member_id}` | Remove a member; a group can never become empty (409) |

- A group is a conversation of kind `group`, so its messages and files follow B2a and B2b.
- Only `group_manager` and `org_admin` can create and change groups (403 for employees). The
  group must be in the caller's organisation (404 otherwise).
- Every change is audited: `group_created`, `group_renamed`, `group_members_added`,
  `group_member_removed`.
- **Front end:** `GroupsScreen`, with the add/remove controls shown only when `can_manage` is true.

## 2. Acceptance criteria as built (one test each)

All tests are in `src/backend/tests/test_messaging.py`.

- [x] AC1 Only group managers and admins can create or manage groups → `test_only_group_managers_and_admins_can_create_or_manage_groups`
- [x] AC2 Member changes keep the group non-empty and are audited → `test_group_member_management_keeps_group_nonempty_and_audits_changes`
- [ ] AC3 The "which groups may this manager manage" rule → **no test yet**; the rule itself needs a group decision (D7)

## 3. Security view against our SRs

| SR | State | Evidence |
|---|---|---|
| SR-AC-02 membership | Partial | Role and organisation are checked; the per-group rule is open (AC3). Details in the private audit, section 3.1 |
| SR-AC-04 server-side checks | Met | The `can_manage` flag only shapes the UI; the API checks again |
| SR-VAL-01 input validation | Deviation | Names 1–100 and lists of up to 100 ids; the group's limits (D7) |
| SR-LOG-01 security events | Met for this feature | All four group changes write an audit row |

## 4. Open points for the group

1. Decide the rule: may a group manager manage every group of the organisation, or only the groups
   they manage? Write it in the requirements (D7) and add the missing test (AC3).
2. Contract v0.2 planned `is_manager` per member; the as-built app uses the role only. Say which one
   is intended in the blueprint.
