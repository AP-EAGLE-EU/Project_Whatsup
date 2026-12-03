# B2b — Attachments and avatars (retro-documentation)

| Field | Value |
|---|---|
| **ID** | B2b (build phase, written after the fact) · group backlog **BE-07 #13** (attachments) with **FE-05 #14**; link taken from contract v0.2, to confirm with the group |
| **Built by** | GitHub user `Productivity-Square` (Evan's account), `1648637` (27/11/2026) · malware scan added later by story CY (personal repo, `cc8a3b9`, 29/11/2026) |
| **Source** | Group repo `jackoturner/WhatsUpTeam_Coursework`, branch `login_branch` (`fb65042`), proposed to `main` as PR #28, not merged on 03/12/2026 |
| **Our copy** | Merged into the personal repo on 29/11/2026 (`9ef727a`); the code is the same on both sides, plus the CY scan |
| **Status** | done (retro, written 03/12/2026) · this file changes no code |
| **Retro written by** | Ambroise, with Claude Code (see `AI_USE.md`, 03/12/2026) |

**Why a retro story.** File upload is one of the riskiest features of any web app (malware, wrong
types, path tricks, files read by the wrong person). It was built in one large commit, so the
method needs a clear list of what it does and what is tested.

## 1. What was built

| Route | What it does |
|---|---|
| `GET /api/conversations/{id}/attachments` | Files of a conversation (members only) |
| `POST /api/conversations/{id}/attachments?confidential=` | Upload a file as a new message (raw body, name in the `X-File-Name` header) |
| `GET /api/conversations/{id}/attachments/{file_id}/preview` | Show the file in the app (inline) |
| `GET /api/conversations/{id}/attachments/{file_id}` | Download (refused with 403 for a confidential file) |
| `POST /api/conversations/{id}/attachments/{file_id}/share` | Re-share to another conversation I belong to; the file keeps its classification |
| `POST` / `DELETE /api/auth/avatar` | Set or remove my avatar |
| `GET /api/users/{user_id}/avatar` | A colleague's avatar (same organisation only) |

- **Size:** attachments up to 10 MiB, avatars up to 2 MiB. The limit is checked on the
  `Content-Length` header and again while the body is read (413).
- **Type:** PDF, PNG, JPEG, WebP and UTF-8 text. The type is found from the first bytes of the
  file and must match the extension; anything else gets 415. Avatars must be images.
- **Names:** the name the user gives is cleaned and only kept as data. On disk each file gets a
  random 32-character name, outside the web root (volume `attachments_data`, folder mode 0700).
- **Responses:** `X-Content-Type-Options: nosniff` and `Cache-Control: private, no-store` on
  previews, downloads and avatars.
- **Audit:** `attachment_uploaded`, `attachment_reshared`, `avatar_uploaded`, `avatar_removed`.
- **Since 29/11/2026 (story CY, cyber profile only):** every upload is scanned by ClamAV before it
  is stored; an infected file gets 422 and an audit event `malware_detected`; if the scanner is
  down the upload is refused (503).
- **Front end:** `FilesScreen`, the upload dialog and the attachment dialogs in Messages.

## 2. Acceptance criteria as built (one test each)

- [x] AC1 An attachment is validated, stored privately and only reachable by members → `test_conversation_attachment_is_validated_private_and_member_scoped` (`test_messaging.py`)
- [x] AC2 Re-sharing keeps the classification and needs membership of both conversations → `test_internal_resharing_preserves_confidentiality_and_requires_membership`
- [x] AC3 Avatars are uploaded by their owner and read inside the same organisation only → `test_avatar_upload_and_reads_are_same_organisation_only`
- [x] AC4 (CY) A clean file is scanned then stored; an infected one is refused, audited and not stored; scanner down = refused → `src/backend/tests/test_malware_scan.py` (6 tests), live: `test/acceptance/test_cy02_antivirus.py`

## 3. Security view against our SRs

| SR | State | Evidence |
|---|---|---|
| SR-FILE-01 size and type limits | Deviation | 10 MiB / 2 MiB and WebP are the group's values, not the SR's (D7) |
| SR-FILE-02 access to stored files | Deviation | Random disk names and member checks; previews and avatars are served inline |
| SR-FILE-03 dangerous types | Met | HTML, SVG and scripts are refused (415) |
| SR-FILE-04 file names | Met | Random disk names; user names kept only as data |
| SR-FILE-05 malware scan | Met (cyber profile) | ClamAV, fail closed; off on the plain development stack |
| — confidential files | No SR yet | The "preview only" classification is not covered by a requirement. Details in the private audit |

## 4. Open points for the group

1. Write a requirement for confidential files, so the classification can be tested (the app's own doc
   already says previews are not DRM).
2. Check in a browser that the PDF and text preview still opens behind the cyber edge (its framing
   headers); details in the private audit, section 3.1.
3. Update `docs/application/README.md`: "uploads are not scanned" is no longer true with the cyber profile.
