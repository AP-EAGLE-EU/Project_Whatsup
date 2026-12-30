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
(for example `Claude Haiku 5.5` or `Claude Opus 5.5n GitHub and ask a team member to review it |

<!--
Add one row per working session. If an output ends up in a submitted artefact,
also cite it in IEEE style in that artefact, e.g.:
Anthropic (2026) Claude Code [AI assistant]. Prompt: "...". Accessed: 24 Oct 2026.
-->
