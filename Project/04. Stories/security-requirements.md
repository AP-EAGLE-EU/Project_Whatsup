# WhatsUp — Security Requirements (moved)

Since **2026-11-22** all security requirements live in **one document**:

**[`../03. Frameworks/cyber_requirements.md`](../03.%20Frameworks/cyber_requirements.md)**

- The requirement IDs are **unchanged** (`SR-AUTH-01` … `SR-WS-04`), so every reference in the
  stories, the ethical-hacking plan and the tests still points to the same requirement.
- Each requirement now carries one tag per framework: `[CE:…]` Cyber Essentials v3.3,
  `[CAF:…]` NCSC CAF 4.0, `[WSTG:OTG-…]` OWASP Testing Guide v4, `[ASVS:…]`, `[T10:…]`, `[STRIDE:…]`.
- New in that document: SR-AUTH-06 (MFA), SR-AUTH-07, SR-AC-06/07 (account lifecycle),
  SR-VAL-05, SR-FILE-05 (malware), SR-LOG-04, SR-CONF-05/06, SR-DEP-03 (14-day patching),
  SR-FE-07 (robustness), the coding rules CR-01…CR-20 enforced by hooks, and the test layers.
- SR-AUTH-01 changed: the minimum password length is now **12** (Cyber Essentials + ASVS).

The previous text is in the Git history of this file (commit `c512ea8` and earlier).
