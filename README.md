# WhatsUp Coursework — Personal Workshop (Ambroise)

Personal workshop for the WhatsUp coursework. Shared team work lives in the **group repo**
(https://github.com/jackoturner/WhatsUp_Coursework). Since 2026-11-29 this repo carries
**Evan's application** merged from the group branch `login_branch` (code identical to it), plus
the cyber hardening of story CY (firewall, Fail2ban, ClamAV, TLS edge), the security framework,
and the personal/project documentation.

## Structure

| Item | Purpose |
|---|---|
| `src/` · `infrastructure/database/` · `scripts/` · `docs/` | Evan's application (group branch `login_branch`): FastAPI backend, React front, MySQL, his guides in `docs/` |
| `compose.yaml` · `package.json` · `.env.example` | Docker Compose stack + npm wrappers; `.env.example` is the template for secrets |
| `compose.cyber.yaml` · `infrastructure/edge*/` · `infrastructure/guard/` · `infrastructure/clamav/` | **Cyber profile** (story CY): TLS edge on 80/443 only, nftables firewall + Fail2ban, ClamAV upload scanning |
| `archive/` | The former mock front-end, kept for reference (not built) |
| `.agents/` · `CLAUDE.md` · `AGENTS.md` | Team AI rules & skills (mirrored in `.claude/skills/`) |
| `.claude/settings.json` · `.claude/hooks/` | Hooks that make AI agents respect `cyber_requirements.md` (block code that breaks coding rules CR-01…CR-20) |
| `test/` | Smoke · acceptance · requirement · monkey tests (Docker) — `bash test/run-tests.sh`; cyber profile — `bash test/run-tests.sh cyber`; Kali outside view — `bash test/run-tests.sh ethic` |
| `AI_USE.md` | AI use log — one row per session |
| `Project/00. Brief/` | `Coursework_Brief.pdf` |
| `Project/01. Way_of_working/` | `Way_of_Working.md` (method + story list) · `Weekly_W01.md`, `Weekly_W02.md`, `Weekly_W03-W06.md` |
| `Project/02. Design/` | `blueprint.md` v2.0 as built (architecture, 36 routes, data model, run modes, assessed build) · `archive/` |
| `Project/03. Frameworks/` | `cyber_requirements.md` (single security requirement source, tagged CE · CAF · WSTG · ASVS · T10) · framework PDFs · `archive/` |
| `Project/04. Stories/` | Story files (B0 and B1a-B4a retro stories of the as-built app, CY cyber hardening; B7 in `archive/`) · `Ethical-Hacking-scenario.md` · `GitHub-issue-comments-FE.md` |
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

**Cyber profile** (story CY) — the same application behind a hardened edge:

```bash
docker compose -f compose.yaml -f compose.cyber.yaml up --build --detach
```

Then open **https://127.0.0.1** (certificate from the coursework's local CA, so the browser
warns once). Only ports 80 (redirect) and 443 are published; 10 refused logins in 5 minutes
ban the address for 10 minutes; uploads are scanned by ClamAV.

**Tests:** `bash test/run-tests.sh` (development stack), `bash test/run-tests.sh cyber`
(cyber profile), `bash test/run-tests.sh ethic` (Kali, outside view). See
[test/README.md](test/README.md), including the Windows 11 + Docker Desktop + WSL set-up.

## Documentation

- [Development and testing](docs/development/README.md)
- [Database and sample data](docs/database/README.md)
- [Demo accounts and sign-in details](docs/demo-accounts/README.md)
- [Application features and permissions](docs/application/README.md)
- [Deployment guidance](docs/deployment/README.md)
- [Security verification plan](docs/security-verification.md)
- [Project overview](docs/overview.md)
- [Project development plan](docs/project-development-plan.md)

## Method

`Project/01. Way_of_working/Way_of_Working.md` holds the method and the story list.
Two gates, unchanged: **no execution without a validated plan**, and **no ship without review**
(second person). Stories are worked one at a time; evidence lands in the artefacts as it matures.

## Related

- Group repo: https://github.com/jackoturner/WhatsUp_Coursework
- AI use log: [AI_USE.md](AI_USE.md)
- Brief: `Project/00. Brief/Coursework_Brief.pdf`
