# What's Up Teams | Way of Working — v2 (simplified)

- **Date:** 04/11/2026 · **Last updated:** 03/12/2026 (story list, timeline, decision log, authority split, evidence and disclosure rules)
- **Status:** Adopted for the personal workshop — group ratification pending
- **Replaces:** v1 proposal of 24 Oct 2026; the ADR folder is folded into §8

## 1. What we are marked on

| # | Artefact                                                                                                                         | Marks | Type       |
|---|----------------------------------------------------------------------------------------------------------------------------------|-------|------------|
| 1 | Scoping Document (app info, architecture, deployment evidence, recon)                                                            | 15    | Group      |
| 2 | Threat Model (STRIDE/PASTA, attack surface, risk matrix, testing plan, risk register)                                            | 35    | Group      |
| 3 | Basic Security Assessment Report (auth/session, API access, XSS, headers, TLS, OWASP Top 10, CVSS scores, evidence, remediation) | 35    | Group      |
| 4 | Reflection (personal contribution + appraisal of the group)                                                                      | 15    | Individual |

70 of the 100 marks sit on the **security analysis**, not on the app itself. The app needs to be up and running locally, and be worth attacking.

## 2. The method, simplified

Story-based pipeline adapted from killer-saas [1]. Six steps, two mechanical gates, no exceptions.

**Per story:** `Research → Design → Plan → Execute → Review → Ship`, with the two gates kept verbatim:

- No execution without a validated plan: the plan must be marked `validated: yes` before anyone writes code or runs a test.
- No ship without review: a second pair of eyes marks `Ship allowed: yes`; only a critical finding blocks the merge.

| Rule             | Detail                                                                       |
|------------------|------------------------------------------------------------------------------|
| Unit of work     | One story = one branch = one PR; squash-merge with at least one reviewer     |
| A stories        | Run in pairs — executor + reviewer; the review gate doubles as cross-checking |
| Short track      | Complexity-1 stories fuse Research + Plan; both gates stay                   |
| Retro story      | Work that was built before it had a story gets a retro story afterwards: what was built, from which commits, which requirements it meets, what is left. Both gates still apply to any change made after it |
| Evidence         | Captured by a **team member**, same day, timestamped, never reconstructed later. All assessment evidence goes to **one private shared place** agreed by the group (never a public repo). The story only records what was captured, when and by whom |
| No public disclosure | The brief (p.4, *Prohibited activities*) forbids disclosing vulnerabilities publicly before the assessment is complete. Until marking is over, findings, exploit steps, proof screenshots and audit reports stay in the private place. Public repos only show requirement IDs and statuses, in neutral words |

## 3. The story list

Status lifecycle: `to-plan → in-progress → in-review → shipped`. A retro story is `done (retro)` once it describes what exists; it is `shipped` when the code it describes is in group `main`. **Assessment stories start once the assessed build is pinned** (one group commit + one start command, decision D4).

### Build phase (B) — one story per member

Since 15/11/2026 the **group's GitHub backlog** (`jackoturner/WhatsUpTeam_Coursework` issues,
Kanban board) is the source of truth for sprint work. Each B story lists the backlog issues it
delivers; progress is reported on the issues themselves.

The real application was built on the group branch `login_branch` between 26/11 and 28/11/2026, faster than the
stories were written. Stories B1a–B4a describe it after the fact (retro), from the code, Evan's backend tests and the
guides in `docs/`. They replace the old B1–B4 plans. That code is in group PR #28 and not yet in group `main`.

| ID | Story | Group backlog (GitHub) | Complexity | Feeds | Owner | Depends | Status |
|----|-------|------------------------|------------|-------|-------|---------|--------|
| B0 | Back-office scaffold (FastAPI MVC + MySQL + Docker) — `04. Stories/B0-back-office-scaffold-retro.md` | BE-01 #2 · FE-01 #3 (closed) | 2 | Artefact 1 | Productivity-Square / Evan-Balson | — | shipped (PR #27, 10/11/2026) |
| — | API contract, entities, conventions (contract v0.2 in the old blueprint) | SH-01 #4 | 2 | — | front + back representatives | — | superseded 29/11/2026 by the real API (blueprint v2.0 "as built"); the group can close SH-01 |
| B1a | Authentication and sessions — `04. Stories/B1a-authentication-and-sessions-retro.md` | BE-03 #6 · FE-02 #7 | 3 | Artefacts 1 & 3 | Evan (backend) · Ambroise (FE-02 login screen) | B0 | done (retro) — in group PR #28 |
| B1b | Organisation isolation and roles — `04. Stories/B1b-organisation-isolation-and-roles-retro.md` | BE-04 #8 | 2 | Artefacts 2 & 3 | Evan | B1a | done (retro) — in group PR #28 |
| B2a | Conversations and messages — `04. Stories/B2a-conversations-and-messages-retro.md` | BE-05 #9 · FE-03 #10 | 3 | Artefacts 1 & 3 | Evan · Ambroise (first version) | B1b | done (retro) — in group PR #28; live delivery (BE-06 #11, WebSocket) was never built |
| B2b | Attachments and avatars — `04. Stories/B2b-attachments-and-avatars-retro.md` | BE-07 #13 | 3 | Artefact 3 | Evan | B2a | done (retro) — in group PR #28 |
| B3a | Groups and membership — `04. Stories/B3a-groups-and-membership-retro.md` | BE-08 #15 | 2 | Artefact 3 | Evan | B2a | done (retro) — in group PR #28 |
| B3b | Organisation administration — `04. Stories/B3b-organisation-administration-retro.md` | BE-08 #15 | 2 | Artefact 3 | Evan | B1b | done (retro) — in group PR #28 |
| B3c | Reporting and audit — `04. Stories/B3c-reporting-and-audit-retro.md` | BE-09 #17 | 2 | Artefacts 2 & 3 | Evan · Ambroise (first version) | B2a | done (retro) — in group PR #28 |
| B4a | Database, seed and devtools — `04. Stories/B4a-database-seed-and-devtools-retro.md` | BE-02 #5 · SH-05 #22 (part) | 2 | Artefact 1 | Evan | B0 | done (retro) — in group PR #28 |
| CY | Cyber hardening of the deployment: TLS edge, firewall (80/443 only), Fail2ban, ClamAV upload scan, Kali outside view — `04. Stories/CY-cyber-hardening.md` | SH-05 #22 (TLS part); the rest is new | 3 | Artefacts 1, 2 & 3 | Ambroise (cyber referent) | B4a, `login_branch` | built tests-first 29/11/2026; in personal `main` 03/12/2026; group PR prepared (stacked on PR #28); GATE 2 pending |
| B7 | Front-end screens, contract-first with a mock build — `04. Stories/archive/B7-front-end-screens.md` | FE-02 … FE-07 | 3 | — | Ambroise | B0 | **archived 29/11/2026**: the group chose Evan's front; the mock front is kept in `archive/mock-frontend/` |
| B5 | Design system & docs infrastructure — tokens/components, report skeletons, IEEE reference list | — | 2 | — | TBD | — | to-plan |
| B6 | PRD freeze, QA acceptance checklist, initial recon notes | SH-02 #19 · SH-04 #21 · SH-06 #23 | 2 | Artefact 1 | TBD | — | to-plan (recon notes now feed the Scoping Document) |
| — | Optional external service | BE-10 #24 · FE-08 #25 (P2) | — | — | — | — | not started (no provider chosen) |

### Assessment phase (A) — 70% of the marks, run in pairs

| ID | Story                                                    | Complexity        | Feeds           | Owner                    | Depends | Status   |
|----|----------------------------------------------------------|-------------------|-----------------|--------------------------|---------|----------|
| A1 | STRIDE threat model over the architecture (re-baseline the group draft `docs/security/threat-model.md` on the assessed build, add SR IDs) | 4 | Artefact 2      | Ambroise (cyber referent)| D4      | to-plan  |
| A2 | Authentication & session testing                         | 2                 | Artefact 3      | pair TBD                 | D4      | to-plan  |
| A3 | Unauthenticated API access testing                       | 2                 | Artefact 3      | pair TBD                 | D4      | to-plan  |
| A4 | Input validation / XSS probe                             | 2                 | Artefact 3      | pair TBD                 | D4      | to-plan  |
| A5 | HTTP security headers + SSL/TLS                          | 1 (short track)   | Artefact 3      | pair TBD                 | D4, CY  | to-plan  |
| A6 | OWASP Top 10 sweep + risk register consolidation         | 3                 | Artefacts 2 & 3 | Ambroise + pair          | A2–A5   | to-plan  |

Evidence follows the rule in §2: captured by a team member the same day and filed in the private shared place, never reconstructed later. A5 runs the short track of §2. The assessment phase is late (nothing started on 03/12/2026): see the re-planned timeline in §7.

## 4. Repository layout (simplified 2026-11-04)

```
/                       # application code + installation (group application, merged from login_branch 29/11/2026)
  src/                  # application source (React front, FastAPI backend)
  infrastructure/       # database, nginx + the cyber profile images (edge, edge-init, guard, clamav)
  compose.yaml          # Docker Compose stack (the group's)
  compose.cyber.yaml    # optional cyber profile overlay (story CY)
  package.json          # dependencies + run scripts
  scripts/              # install / seed / run helpers
  test/                 # smoke, acceptance, requirement, monkey and cyber suites (pytest + Playwright, run in Docker)
  docs/                 # the group's as-built guides: application, database, deployment, development, security
  archive/              # the retired mock front-end (story B7); test/archive/ holds its tests
  .env.example          # environment template — no secrets committed
  .agents/              # rules & skills (+ .claude/skills mirror, .claude/hooks)
  CLAUDE.md AGENTS.md   # agent instructions
  README.md AI_USE.md   # repo guide + AI declaration log
Project/                # coursework method and documentation only
  00. Brief/            # Coursework_Brief.pdf
  01. Way_of_working/   # this file + weekly reports (Weekly_W01.md, Weekly_W02.md, Weekly_W03-W06.md, …)
  02. Design/           # blueprint.md (v2.0 "as built") · archive/ (retired sources, blueprint v1.3)
  03. Frameworks/       # cyber_requirements.md (single requirement source) + PDFs: Cyber Essentials v3.3, NCSC CAF 4.0, OWASP Testing Guide v4 · archive/ (old baselines)
  04. Stories/          # B0 + B1a–B4a retro stories, CY, Ethical-Hacking-scenario.md, security-requirements.md (pointer) · archive/ (B7)
  05. Deliverables/     # Scoping-document.md · Threat-model.md · Security-assessment-report.md · Reflection.md
```

Retired with this restructure: `000-adopt-adapted-killer-saas.md` (folded into this file, §2 and §8); `PRD.md`, `overview.md`, `architecture.md`, `design-system.md` archived in `02. Design/archive/` — their content lives on in `02. Design/blueprint.md`.

**Authority split (D6, accepted 03/12/2026).** Two folders, two jobs, no copy between them:

| Folder | Is the authority for | Examples |
|---|---|---|
| `Project/` | **The method**: the brief, how we work, design decisions, the security requirements (SR/CR/ORG), the stories, the four deliverables and the evidence rules | this file, `blueprint.md`, `cyber_requirements.md`, the stories, `05. Deliverables/` |
| `docs/` | **How the app is built and run, as it is today**: run it, database, deployment, features and roles | `docs/application/`, `docs/database/`, `docs/deployment/`, `docs/development/` |

When the two disagree, the code decides what is true, `docs/` is fixed to match it, and `Project/` records whether that is what we wanted. The threat model has one master file (`docs/security/threat-model.md`); the deliverable `05. Deliverables/Threat-model.md` points to it at a pinned commit.

## 5. Tools & conventions

- **GitHub group repo** (`jackoturner/WhatsUpTeam_Coursework`, formerly `WhatsUp_Coursework`) for all shared work. This personal repo is a workshop: it holds the group app merged from `login_branch` plus the method. Work goes back to the group only as clean PR branches cut from a group branch, never from the personal history.
- **Docker workstation** for the local instance — the brief wants deployment evidence.
- **IEEE referencing** for every citation in the artefacts.
- **Public repos:** both repos are public at the moment. The disclosure rule of §2 applies to every commit, PR description and issue comment.

## 6. Use of AI

Full log in `AI_USE.md` at the repo root. Policy in one line: **AI assists planning and code; humans execute the assessment tests and capture evidence.** AI may run development checks while code is being written (unit, smoke, requirement tests in Docker); these runs are declared in the log and are never used as evidence. Commits made with AI assistance carry `Co-Authored-By`.

## 7. Timeline to 05 Jan 2027 (≈10 weeks)

Re-planned on 03/12/2026. Weeks run Monday to Sunday; on that day there are 34 days left, holidays included.

| When                 | Milestone                                                                        | State    |
|----------------------|----------------------------------------------------------------------------------|----------|
| W01 (by 31/10)       | Method drafted (v1 proposal)                                                     | done     |
| W02 (02–08/11)       | Stack adopted + OWASP baseline + restructure (this v2)                           | done     |
| W03 (09–15/11)       | Scaffold merged (PR #27); front contract-first with a mock (B7, archived later)  | done     |
| W04 (16–22/11)       | One requirement source (`cyber_requirements.md`), coding-rule hooks, requirement tests | done |
| W05 (23–29/11)       | Real app built on `login_branch` (PR #28); merged into the personal repo; story CY tests-first | done |
| W06 (30/11–06/12) — current | Pre-merge audit; method aligned with the real app; personal `main` updated; one PR to the group; **PR #28 reviewed and merged by the group; assessed build pinned (D4)** | current |
| W07 (07–13/12)       | Scoping Document (Artefact 1) with human-captured deployment evidence; A1 threat model re-baselined on the assessed build | planned |
| W08 (14–20/12)       | A2–A5 run by pairs, evidence in the private place; risk matrix and risk register drafted | planned |
| W09 (21–27/12)       | A6 OWASP Top 10 sweep, CVSS review, Security Assessment Report drafted (holiday week: less capacity) | planned |
| W10 (28/12–05/01)    | Consolidation, referencing, individual Reflections, proofread, PDFs, submit on Moodle by 05/01/2027 | planned |

## 8. Decision log

Replaces the old ADR folder. Dated bullets:

- **24/10/2026** — Method proposed: killer-saas adaptation (story pipeline + two gates).
- **04/11/2026** — Team dev model adopted (React/FastAPI/MySQL) — challenged via the OWASP requirements (`04. Stories/security-requirements.md`).
- **04/11/2026** — OWASP ASVS/WSTG baseline adopted (see `03. Frameworks/`).
- **04/11/2026** — Simplified folder structure (§4 above).
- **10/11/2026** — Back-office scaffold merged in the group repo (PR #27, commit `0e5302d`); retro-documented as story B0 on 15/11/2026.
- **15/11/2026** — Front built **contract-first** (story B7): API contract v0.1 in the Blueprint §4, a mock build for demos and acceptance tests, no change to the group's back-office code. B1–B3 now cover the API only.
- **15/11/2026** — The group's **GitHub backlog** becomes the source of truth for sprint work; B stories map to the backlog IDs (table §3). Contract upgraded to **v0.2** as the draft for SH-01 #4: "conversations" (direct + group) replace "channels", plus members, directory, reports and WebSocket conventions. New SR-WS group; EH-17 added; the EH table is the plan for SH-03 #20.
- **15/11/2026** — NCSC **CAF 4.0** added as the organisational assurance lens (`03. Frameworks/caf-4.0-baseline.md`); new SR-FE group for the front — *proposal, group agreement pending*.
- **15/11/2026** — Smoke + acceptance tests live in `/test` and run in Docker (Playwright image), because the team removed browser tooling from the front package (commit `53b3f07`).
- **22/11/2026** — **One requirement source**: `03. Frameworks/cyber_requirements.md` merges Cyber Essentials v3.3, NCSC CAF 4.0, OWASP Testing Guide v4, ASVS and Top 10 (one tag per framework on every requirement); the old baselines are archived and `security-requirements.md` points to it (IDs unchanged). Coding rules CR-01…CR-20 are enforced by Claude Code hooks (`.claude/hooks/`, `.claude/settings.json`). New test layers: requirement tests and monkey tests; **ethic_cyber_tests** planned after the mock is validated. Password minimum raised to 12 (SR-AUTH-01) — *proposal, group agreement pending*.
- **26/11 – 28/11/2026** — The group builds the real application on the branch `login_branch` (Evan and Ambroise): sign-in and sessions, organisation isolation and roles, conversations and messages, attachments and avatars, groups, administration, reporting and audit, demo seed. It is open as group **PR #28**; group `main` still holds the scaffold. A first group threat model (`docs/security/threat-model.md`) is added on 28/11.
- **29/11/2026** — `login_branch` is merged into the personal repo. Ambroise chose **Evan's front** (the mock front of B7 goes to `archive/`, B7 is archived) and a **Kali container** for the outside view of the deployment. Contract v0.2 is superseded by the real API. Story **CY** is built tests-first (failing tests committed before the code) as an optional overlay, `compose.cyber.yaml`; the group's `compose.yaml` is not changed.
- **03/12/2026** — Pre-merge audit of the personal repo against the group repo, the method and the brief. The report is kept in a private place, outside the repos (disclosure rule, §2). It lists decisions D1–D7.
- **03/12/2026** — **D6 accepted:** `Project/` = method, `docs/` = as-built how-to (§4).
- **03/12/2026** — **Evidence rule** (one private shared place, captured by humans) and **no-public-disclosure rule** adopted (§2).
- **03/12/2026** — Ambroise decided to merge the clean commit `d11e941` into personal `main`. An unrelated commit made after it is left out. The method is aligned with the real app at the same time: blueprint v2.0 "as built", `cyber_requirements.md` v1.2, retro stories B1a–B4a, B7 archived, this file, a W03–W06 catch-up report.
- **03/12/2026** — **One PR** to the group repo with the CY work, built on a new branch cut from `login_branch` and stacked on PR #28 (its base becomes `main` once PR #28 is merged). Method files, the archive and personal files never go into a group PR.
- **03/12/2026** — Still pending: D1–D2 (clean-up of the unrelated commit), D3 (repo visibility, ask the module leader if unsure), D4 (which build is assessed), D5 (the group reviews and merges PR #28), D7 (requirement values against Evan's design choices, one group decision per line).

## 9. Method source

[1] M. Codeur, *killer-saas DOC.md*, GitHub, 2026. [Online]. Available: https://github.com/MikeCodeur/killer-saas/blob/main/DOC.md
