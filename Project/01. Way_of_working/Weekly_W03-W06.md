# WhatsUp Coursework | Weekly Status Report — catch-up W03 to W06

| Field | Detail |
|:------|:-------|
| **Week** | 3 to 6 of 10 (catch-up report: no weekly report was sent after W02; final submission on Moodle: 05/01/2027) |
| **Date sent** | 03/12/2026 |
| **Prepared by** | Ambroise PETIN, on behalf of the group |
| **GitHub** | https://github.com/jackoturner/WhatsUpTeam_Coursework (group, formerly `WhatsUp_Coursework`)<br>https://github.com/AP-EAGLE-EU/Project_Whatsup (personal workshop) |
| **Sent to (Sponsor)** | [To complete] |

## Weekly status

| Item | Status |
|:-----|:-------|
| **Overall Status Grade** | 🟠 **Amber** |
| **Comments on Status Grade** | The application is built and runs locally, with an optional cyber profile. But the assessment phase (70% of the marks) has not started, the four deliverable files are empty, and the real app (group PR #28) is not yet reviewed or merged into group `main`. 34 days are left, holidays included. |
| **Group Corrective Action Required** | • Review and merge PR #28 (`login_branch` → `main`) this week<br>• Pin the assessed build: one group commit + one start command (D4)<br>• Agree the requirement values that differ from the app's design choices (D7)<br>• Form the A2–A5 pairs and start the Scoping Document |
| **Sponsor Corrective Action Required** | • Confirm in writing whether public repos are acceptable before marking, given the disclosure rule of the brief (p.4) |
| **Accomplishments Last Weeks** | See the week-by-week table below |
| **Action Items for This Week** | • Personal `main` updated with the merged app and the aligned method (done 03/12)<br>• One PR to the group with the cyber profile, stacked on PR #28<br>• GATE 2 review of that PR by a team member; tests re-run by a human |
| **Action Items for Next Week** | • Scoping Document (Artefact 1) with deployment evidence captured by a team member<br>• A1: re-baseline the group threat model on the assessed build and add SR IDs<br>• First A2–A5 test sessions, evidence filed the same day in the private shared place |

## Week by week

| Week | Dates | What happened |
|:-----|:------|:--------------|
| **W03** | 09/11 – 15/11 | • Back-office scaffold merged in group `main` (PR #27, 10/11); documented as retro story B0<br>• Front built contract-first with a mock build (story B7); contract v0.2 aligned with the group's GitHub backlog (issues #2–#25)<br>• Smoke and acceptance tests running in Docker (Playwright image)<br>• Roehampton green adopted for the UI |
| **W04** | 16/11 – 22/11 | • One requirement source: `cyber_requirements.md` (Cyber Essentials v3.3, NCSC CAF 4.0, OWASP Testing Guide v4, ASVS, Top 10)<br>• Coding rules CR-01…CR-20 checked by Claude Code hooks<br>• New test layers: requirement tests and seeded monkey tests<br>• Blueprint v1.3 |
| **W05** | 23/11 – 29/11 | • The real application built on the group branch `login_branch` (26–28/11, Evan and Ambroise): sign-in and sessions, organisation isolation, conversations and messages, attachments and avatars, groups, administration, reporting and audit, demo seed, phpMyAdmin for local use. Open as group PR #28<br>• First group threat model (`docs/security/threat-model.md`, 28/11)<br>• 29/11: the app merged into the personal workshop; Evan's front kept, the mock front archived (B7 archived)<br>• 29/11: story CY built tests-first as an optional overlay `compose.cyber.yaml`: TLS edge, firewall with only 80/443 open, Fail2ban, ClamAV scan of uploads, Kali container for the outside view |
| **W06** | 30/11 – 06/12 (so far) | • 01/12: a draft of API contracts pushed on the group branch `jonathan_branch_1`<br>• 03/12: pre-merge audit of the personal workshop against the group repo, the method and the brief (report kept private)<br>• 03/12: method aligned with the real app: blueprint v2.0 "as built", `cyber_requirements.md` v1.2, eight retro stories (B1a–B4a), B7 archived, Way of Working updated (story list, timeline, decision log, authority split, evidence and disclosure rules)<br>• 03/12: personal `main` updated from the clean commit `d11e941`; one PR to the group prepared |

## Where we stand

| Phase | State on 03/12/2026 |
|:------|:--------------------|
| Build (B) | Done in code, documented as retro stories B1a–B4a. Not yet in group `main` (PR #28). Live delivery by WebSocket (BE-06) was never built. |
| Cyber profile (CY) | Built and tested as development checks. Waits for GATE 2 review, the human test runs, and the group PR. |
| Assessment (A1–A6) | Not started. Re-planned for W07–W09 (Way of Working §7). |
| Deliverables | The four files in `Project/05. Deliverables/` are still empty. |

Who owns what is now written down: `Project/` holds the method and `docs/` holds the as-built guides (decision D6, Way of Working §4).

## Grade key

| Grade | Meaning |
|:------|:--------|
| 🟢 **Green** | On track. No sponsor action needed. |
| 🟠 **Amber** | At risk. The group has a recovery plan and informs the sponsor. |
| 🔴 **Red** | Off track. Sponsor action needed to protect the deadline. |
