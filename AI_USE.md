# AI Use Log — WhatsUp Coursework

**Tool:** Claude Code (Anthropic), via VS Code extension
**Policy:** the module brief (CMP-X306) permits AI use if acknowledged and outputs are
cited (IEEE style). "Testing only using AI" is prohibited — AI is used as part of a
manual methodology only.

**In practice:**

| Activity | AI allowed? |
|---|---|
| Writing the application code | ✅ Yes — declared (commit trailer + this log + IEEE citation where it lands in the submission) |
| Preparing tests (plans, helper scripts, explaining how a tool works, cross-checking interpretation) | ✅ Yes — same declaration |
| Running development checks while code is written (unit, smoke, acceptance, requirement and cyber suites in Docker) | ⚠️ Yes, declared — these runs only tell the developer whether the code works. They are **never** assessment evidence |
| Executing the assessment tests (Burp, curl, browser, scanner) | ❌ No — human hands on keyboard, always |
| Capturing evidence (timestamped screenshots, terminal output) | ❌ No — a team member's own screen, a team member's screenshot |
| Judging findings & CVSS scores | Ours — AI may be a sounding board, never the assessor |
| Individual Reflections | ❌ No ghostwriting — AI may review it, not write it |

**AI ran development tests, never evidence.** Since 15/11/2026 Claude Code has run test suites
during development (see the log rows). One outside-view dry run from the Kali container (29/11)
was labelled `AI-dry-run-not-evidence`. None of these runs is used in an artefact: every result
that goes into a deliverable is run again and captured by a team member, as the brief requires
("testing only using AI" is prohibited).

Commits created with AI assistance carry a `Co-Authored-By: Claude …` trailer naming the model
(for example `Claude Haiku 5.5` or `Claude Opus 5.5`), visible in `git log`.

## Log

| Date | Task | AI contribution | My verification / changes |
|---|---|---|---|
| 24/10/2026 | Read coursework brief, analysed AI policy | Extracted and summarised brief text (PDF → text) | Read the original PDF; confirmed summary against it |
| 24/10/2026 | Workshop folder structure + README | Proposed structure and drafted README | Reviewed; aligned folder names with my usual method |
| 24/10/2026 | Note de cadrage for the group | Drafted the full note | Reviewed every section; to be amended after group discussion |
| 24/10/2026 | Aligned method & structure with killer-saas (user's own method) | Summarised killer-saas DOC.md; rewrote note, story template, stories.md, ADR 000 | Checked adaptation keeps gates and manual-execution rule required by the brief |
| 24/10/2026 | Renamed framing note → `Way_of_Working.md`; drafted PRD, architecture, design system, 12-story breakdown (B/A) | Proposed the WhatsUp chat app, Flask/SQLite/nginx stack, story split and owners | Cross-checked against the brief: all six assessed test areas are covered by the app's surface; group acceptance pending (ADR 001) |
| 04/11/2026 | OWASP security requirements + ethical hacking scenario + OWASP baseline note (branch `docs/owasp-security-baseline`) | Drafted the three documents from the group's rules/skills, PRD, architecture and the balson scaffold; mapped ASVS chapters, WSTG categories, Top 10 and CVSS | Review pending: I check each SR/EH against the real app surface; group ratification still open |
| 04/11/2026 | Restructure: balson scaffold (code + `.agents` rules/skills) adopted at repo root; design docs merged into `Project/02. Design/blueprint.md`; Way of Working v2; README; Weekly_W02; OWASP docs relocated to `Project/04. Stories/` with links fixed | Executed the restructure and the scaffold copy; drafted Blueprint / Way of Working / README / Weekly_W02 via 4 parallel sub-agents + 3 verification critics (workflow `whatsup-docs-restructure`) | Review pending: I verify each merged section against the four sources; group ratification of WoW v2 + stack decision still open |
| 15/11/2026 | Story B7 front-end + B0 retro + CAF 4.0 baseline + tests | Compared the group repo (`0e5302d`) with our root; wrote the API contract v0.1, the React screens (live + mock API), the `test/` smoke & acceptance suites, Blueprint §4/§6/§7/§9, SR-FE group, CAF 4.0 mapping, stories B0 and B7, Way of Working updates | I chose the "contract + mock" option. The type-check and build passed in Docker, in both modes. Still to do: read every screen and test, run `bash test/run-tests.sh` myself, get the GATE 2 review, and ask the group to agree on CAF / SR-FE |
| 15/11/2026 (later) | Align B7 with the group's GitHub backlog (FE-02…FE-08) | Read the issues (public API, read-only); contract v0.2 (conversations, members, directory, reports, WebSocket conventions) as draft for SH-01; WebSocket client + mock event bus, members panel, reports list, upload progress; tests per issue checkbox (45); docs (Blueprint v1.2, SR-WS, EH-17, B7/B0, Way of Working); comment texts for the issues | I said "Go". 45/45 tests passed in Docker, twice for acceptance. Still to do: post the issue comments myself, agree SH-01 with the back team, review |
| 22/11/2026 | `cyber_requirements.md` (CE v3.3 + CAF 4.0 + OWASP Testing Guide v4 + ASVS + Top 10, tagged), Claude Code hooks, requirement and monkey tests, blueprint v1.3 | Extracted the three PDFs; merged the SRs into one tagged document; wrote the rule engine and the hooks (`.claude/hooks/`, `.claude/settings.json`); requirement tests (rules, config, build, catalogue) and seeded monkey tests; raised the password minimum to 12; updated the blueprint, the stories, the Way of Working and the READMEs | I asked for it. Still to do: read the requirement list against the three PDFs, activate the hooks (`/hooks` or restart), run the tests myself, and get the group to agree |
| 26/11/2026 *(row added late, on 03/12/2026)* | FE-02 login screen and protected routes; conversations, messages and message reporting — pushed to the group branch `login_branch` (commits `ada4355`, `823a39b`) | Claude Code (model named in the commit trailers: Claude Haiku 5.5) wrote the sign-in screen, sign-out, session-expired notice and route guard, the Docker test runner with smoke and FE-02 tests, the chat screen, the report form and the backend parts for conversations, messages and reports | Both commits carry the AI trailer. What I checked at the time was not written down, so I cannot list it here. Evan reworked much of this code the next day. Still to do: the code is reviewed by a team member as part of group PR #28 |
| 28/11/2026 *(row added late, on 03/12/2026)* | Group threat model draft `docs/security/threat-model.md` (commit `fb65042` on `login_branch`); personal repo update `9b9cd14` (pushes the work of 22/11, already logged above) | **Not confirmed from the files.** `fb65042` has no AI trailer and the document has no AI statement, so this log cannot say whether AI helped write the threat model. [To complete by me: AI help yes / no, and for which parts] | Still to do: complete this row; add author, date, the commit it analyses and an AI statement at the top of the threat model; get a team member's review before it becomes the group master for Artefact 2 |
| 29/11/2026 | Merge of Evan's application (group `login_branch`) + story CY: nftables firewall (80/443 only), Fail2ban, ClamAV upload scanning, TLS edge, Kali container | Merged with `--allow-unrelated-histories` on branch `feat/cyber-hardening` (mock front archived); wrote the requirements SR-CONF-07/SR-AUTH-08, story CY, then the tests first (`b6fe18d`, red), then the code: `compose.cyber.yaml`, edge/guard/edge-init images, ClamAV client in the backend, Kali tool box and outside-view script; ran the suites as development checks (cyber 29 passed, requirements 141 passed + 2 xfail, backend 41 passed) and one Kali dry run (marked `AI-dry-run-not-evidence`) | I chose Evan's front and the Kali container. Still to do: review the diff (GATE 2), run `bash test/run-tests.sh cyber` and `ethic` myself for the evidence, run EH-03 by hand, tell Evan about the findings listed in story CY |
| 03/12/2026 | Pre-merge audit of the personal repo against the group repo, the method (`Project/`) and the brief | Claude Code ran a multi-agent audit (read-only: no code, branch or remote changed). Every finding was re-checked by a second agent. It wrote a report with decisions D1–D7 and a status for each of the 65 requirements. The report is kept in a private place outside the repos, because the brief forbids public disclosure of vulnerabilities before marking | I asked for it. Still to do: read the whole report, decide D1–D5 and D7, raise the application findings with the group in private |
| 03/12/2026 (later) | Method aligned with the real app; merge into personal `main`; one PR prepared for the group repo | Claude Code updated the method from the audit: blueprint v2.0 "as built" (v1.3 archived), `cyber_requirements.md` v1.2, retro stories B1a–B4a, B7 archived, CY in the story list, ethical-hacking scenario, Way of Working (story list, timeline, decision log, authority split, evidence and disclosure rules), Weekly W03–W06 and this log. It merged the clean commit `d11e941` into `main` (an unrelated later commit is left out) and prepared one PR branch for the group repo, cut from `login_branch` (story CY code, tests and configuration only — no method or personal files). Any test it ran during this work was a development check, not evidence | I asked for the merge and the PR and accepted D6 (authority split). Still to do: read every updated document (GATE 2), review the PR diff, run the tests myself for the evidence, open the PR on GitHub and ask a team member to review it |

<!--
Add one row per working session. If an output ends up in a submitted artefact,
also cite it in IEEE style in that artefact, e.g.:
Anthropic (2026) Claude Code [AI assistant]. Prompt: "...". Accessed: 24 Oct 2026.
-->
