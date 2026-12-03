# B2a — Conversations and messages (retro-documentation)

| Field | Value |
|---|---|
| **ID** | B2a (build phase, written after the fact) · group backlog **BE-05 #9** (direct and group conversations, messages) with **FE-03/FE-04**; link taken from contract v0.2, to confirm with the group |
| **Built by** | First version: `AP-EAGLE-EU`, `823a39b` (26/11/2026) · extended by GitHub user `Productivity-Square` (Evan's account), `1648637` (27/11/2026) |
| **Source** | Group repo `jackoturner/WhatsUpTeam_Coursework`, branch `login_branch` (`fb65042`), proposed to `main` as PR #28, not merged on 03/12/2026 |
| **Our copy** | Merged into the personal repo on 29/11/2026 (`9ef727a`); the code is the same on both sides |
| **Status** | done (retro, written 03/12/2026) · this file changes no code |
| **Retro written by** | Ambroise, with Claude Code (see `AI_USE.md`, 03/12/2026) |

**Why a retro story.** Messaging is the core of the app and the largest attack surface (stored
text shown in other people's browsers). The routes also moved away from contract v0.2, so the
method needs the real list.

## 1. What was built

| Route | What it does |
|---|---|
| `GET /api/contacts` | Active colleagues of my organisation |
| `GET /api/conversations` | My direct and group conversations |
| `POST /api/conversations/direct` | Start a direct chat with a colleague, or get the one that already exists |
| `GET /api/conversations/{id}/messages?limit=` | Last messages, oldest first (`limit` 1–100, default 50) |
| `POST /api/conversations/{id}/messages` | Send a message (1–500 characters, not blank) |
| `GET /api/messages/{id}` | One message, prepared for the report dialog (B3c) |

- A conversation is either `direct` (two people) or `group` (B3a). Both live in the
  `conversations` and `conversation_members` tables; messages are in `messages`.
- Every function checks that the caller is a member and that the conversation is in the caller's
  organisation (`require_conversation_member`, B1b).
- A direct chat refuses myself, an inactive user and a user of another organisation (404).
- The message text is stored as typed and returned as JSON. React shows it as text.
- **No live updates.** Contract v0.2 planned a WebSocket (`/api/ws`); it was not built. The list
  is loaded when a conversation opens and after the user sends a message.
- **Front end:** `ChatsScreen` (Messages) and `ContactsScreen`.

## 2. Acceptance criteria as built (one test each)

All tests are in `src/backend/tests/test_messaging.py`.

- [x] AC1 A user can start a direct chat in their organisation, and the same chat is reused → `test_active_user_can_start_or_reuse_same_organisation_direct_chat`
- [x] AC2 A direct chat with myself, an inactive user or another organisation is refused → `test_direct_chat_rejects_self_inactive_and_cross_organisation_contacts`
- [x] AC3 Starting a direct chat needs the CSRF token → `test_starting_direct_chat_requires_csrf`
- [x] AC4 A member sends and reads messages → `test_member_sends_and_reads_messages`
- [x] AC5 Sending needs the CSRF token and a non-blank body → `test_sending_requires_csrf_token_and_a_non_blank_body`
- [x] AC6 A non-member gets 404 → `test_non_members_get_not_found_for_conversation_messages`
- [x] AC7 A member can open a message for reporting, with the e-mail domain it contains → `test_member_reads_reportable_message_with_detected_domain`

## 3. Security view against our SRs

| SR | State | Evidence |
|---|---|---|
| SR-VAL-01 input validation | Deviation | Validated by Pydantic, but with the group's limits (message 500, names 100) instead of the SR's; group decision (D7) |
| SR-VAL-02 output encoding | Met | JSON API, React text rendering, CSP in the built images |
| SR-VAL-03 parameterised queries | Partial | ORM everywhere in the app; one development-only exception (B4a) |
| SR-VAL-04 mass assignment | Met | Fields copied one by one; organisation id taken from the session |
| SR-AC-02 / SR-AC-03 | Partial | See B1b |
| SR-WS-01…04 live channel | Not applicable | No WebSocket in the as-built app |

## 4. Open points for the group

1. Mark contract v0.2 as superseded (29/11/2026) and use the route table above as the real contract.
2. Decide if live updates are still in scope. If not, remove "REST and WebSockets" from the group docs
   and the AI rules, so nobody tests a feature that does not exist.
3. Agree the length limits (D7) and write them once, in the requirements.
