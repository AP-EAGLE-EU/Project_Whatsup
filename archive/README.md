# Archive — kept for reference, not built, not tested

| Folder | What it is | Why it is here |
|---|---|---|
| `mock-frontend/` | Ambroise's front-end with the in-browser mock (`VITE_API_MODE=mock`, contract v0.2, demo users) | Replaced on 2026-11-29 by Evan's front-end from the group branch `login_branch`, which talks to the real backend. |
| `../test/archive/mock/` | Smoke and acceptance tests (FE-02…FE-07, B7) that only ran against the mock build | They need the mock front above; the live versions live in `test/smoke` and `test/acceptance`. |

Nothing in this folder is started by `compose.yaml` or collected by `pytest`.
