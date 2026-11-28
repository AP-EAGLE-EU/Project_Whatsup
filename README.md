# WhatsUp Coursework — Personal Workshop (Ambroise)

Personal workshop for the WhatsUp coursework. Application code and shared team work live in
the **group repo** (https://github.com/jackoturner/WhatsUp_Coursework). This repo carries the
adopted scaffold (binaries + code + installation at the root, per the 2026-11-04 decision),
the OWASP security framework, and the personal/project documentation.

## Structure

| Item | Purpose |
|---|---|
| `src/` · `infrastructure/` · `scripts/` | Adopted WhatsUpTeam scaffold — backend (FastAPI), frontend, MySQL infrastructure, env prep |
| `compose.yaml` · `package.json` · `.env.example` | Docker Compose stack + npm wrappers; `.env.example` is the template for secrets |
| `.agents/` · `CLAUDE.md` · `AGENTS.md` | Team AI rules & skills (mirrored in `.claude/skills/`) |
| `.claude/settings.json` · `.claude/hooks/` | Hooks that make AI agents respect `cyber_requirements.md` (block code that breaks coding rules CR-01…CR-20) |
| `test/` | Smoke · acceptance · requirement · monkey tests (Docker) — `bash test/run-tests.sh`; ethic_cyber tests planned |
| `AI_USE.md` | AI use log — one row per session |
| `Project/00. Brief/` | `Coursework_Brief.pdf` |
| `Project/01. Way_of_working/` | `Way_of_Working.md` (method + story list) · `Weekly_W0x.md` |
| `Project/02. Design/` | `blueprint.md` (design, overview, scoping, architecture, API contract, design system) |
| `Project/03. Frameworks/` | `cyber_requirements.md` (single security requirement source, tagged CE · CAF · WSTG · ASVS · T10) · framework PDFs · `archive/` |
| `Project/04. Stories/` | Story files (B0 retro, B7 front) · `Ethical-Hacking-scenario.md` · `GitHub-issue-comments-FE.md` |
| `Project/05. Deliverables/` | Four graded artefacts: Scoping (15) · Threat Model (35) · Security Assessment Report (35) · Reflection (15) |

70% of the marks sit on security analysis — the framework and stories feed artefacts 2 and 3.

## Quick start

```bash
cp .env.example .env   # then set the MySQL credentials
npm run dev            # prepares env, builds and starts the compose stack
```

| Command | Does |
|---|---|
| `npm run dev` | `docker compose up --build` (runs `scripts/prepare-env.mjs` first) |
| `npm run stop` | `docker compose down` |
| `npm run logs` | Follow service logs |

Frontend on `127.0.0.1:3000` (`FRONTEND_PORT` overridable); backend health at `/api/health`.

**Tests and mock demo** (story B7): `bash test/run-tests.sh` runs the smoke + acceptance suites in
Docker and leaves the mock front (every screen, fictional demo data) on `127.0.0.1:3001`.
See [test/README.md](test/README.md), including the Windows 11 + Docker Desktop + WSL set-up.

## Method

`Project/01. Way_of_working/Way_of_Working.md` holds the method and the story list.
Two gates, unchanged: **no execution without a validated plan**, and **no ship without review**
(second person). Stories are worked one at a time; evidence lands in the artefacts as it matures.

## Related

- Group repo: https://github.com/jackoturner/WhatsUp_Coursework
- AI use log: [AI_USE.md](AI_USE.md)
- Brief: `Project/00. Brief/Coursework_Brief.pdf`
