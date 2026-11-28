"""Monkey tests — random use of the UI must never break it (SR-FE-07, SR-ERR-01, SR-VAL-01).

A seeded "monkey" clicks random links and buttons, types random text in random fields and
picks random options. After every action the page must have no uncaught JavaScript error,
no console error and still show the application (no blank screen).

Reproducible: the same seed replays the same walk. Tune with MONKEY_SEEDS="11,22,33" and
MONKEY_STEPS=60 (environment variables).
"""

import os
import random
import re

import pytest
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Page

from conftest import DEMO_PASSWORD

pytestmark = pytest.mark.monkey

STEPS = int(os.environ.get("MONKEY_STEPS", "60"))
SEEDS = [int(seed) for seed in os.environ.get("MONKEY_SEEDS", "11,22,33").split(",")]
USERS = ["alice", "bob", "grace", "itadmin", "mallory"]
TEXTS = [
    "",
    " ",
    "hello",
    "Ünïcödé ✓ 🚀 你好",
    "مرحبا بالعالم",
    "a" * 1500,
    "<>&\"'",
    "1234567890" * 3,
    "line one\nline two",
    "   spaces around   ",
    "%s %d {0} ${x}",
    "null",
    "-1",
    "general",
    "design-team",
]
INTERACTIVE = (
    "main a[href]:not([download]), header a[href], button:not([disabled]), "
    "input:not([type=file]):not([disabled]), textarea:not([disabled]), select:not([disabled])"
)
# Chrome logs every 4xx/5xx response as a console error; those are expected API answers.
EXPECTED_CONSOLE = re.compile(r"Failed to load resource: the server responded with a status of 4\d\d")


def watch_errors(page: Page) -> list:
    errors = []
    page.on("pageerror", lambda exc: errors.append(f"uncaught: {exc}"))
    page.on(
        "console",
        lambda msg: errors.append(f"console.error: {msg.text}")
        if msg.type == "error" and not EXPECTED_CONSOLE.search(msg.text)
        else None,
    )
    return errors


def sign_in_attempt(page: Page, rng: random.Random, log: list) -> None:
    user = rng.choice(USERS)
    log.append(f"sign in as {user}")
    page.get_by_label("Username").fill(user)
    page.get_by_label("Password", exact=True).fill(DEMO_PASSWORD)
    page.get_by_role("button", name="Sign in").click()
    page.wait_for_timeout(300)


def random_action(page: Page, rng: random.Random, log: list) -> None:
    if page.url.rstrip("/").endswith("/login") and rng.random() < 0.6:
        sign_in_attempt(page, rng, log)
        return
    elements = page.locator(INTERACTIVE)
    count = elements.count()
    if count == 0:
        # e.g. "Loading…": wait instead of pressing Back, which could leave the app (about:blank).
        log.append("nothing to click yet: wait")
        page.wait_for_timeout(300)
        return
    element = elements.nth(rng.randrange(count))
    if not element.is_visible():
        return
    tag = element.evaluate("node => node.tagName.toLowerCase()")
    kind = (element.get_attribute("type") or "").lower()
    label = (element.get_attribute("aria-label") or element.inner_text() or element.get_attribute("name") or "")[:40]
    if tag in ("input", "textarea") and kind not in ("checkbox", "radio", "submit", "button"):
        text = rng.choice(TEXTS)
        log.append(f"type {text[:20]!r} in {tag} {label!r}")
        element.fill(text, timeout=2000)
        if rng.random() < 0.3:
            element.press("Enter", timeout=2000)
    elif tag == "select":
        options = element.locator("option").count()
        if options:
            index = rng.randrange(options)
            log.append(f"select option {index} in {label!r}")
            element.select_option(index=index, timeout=2000)
    else:
        log.append(f"click {tag} {label!r}")
        element.click(timeout=2000)


def run_monkey(page: Page, start_url: str, seed: int, steps: int) -> None:
    rng = random.Random(seed)
    errors = watch_errors(page)
    log = []
    page.goto(start_url)
    for step in range(steps):
        try:
            random_action(page, rng, log)
        except PlaywrightError:
            log.append("action skipped (element changed while acting)")
        page.wait_for_timeout(80)
        context = f"seed={seed} step={step} url={page.url}\nlast actions: {log[-12:]}"
        assert page.url.startswith(start_url.rsplit("/", 1)[0]), f"left the application\n{context}"
        assert page.locator("#root").count() == 1, f"application root missing\n{context}"
        root_text = page.locator("#root").inner_text(timeout=5000).strip()
        assert not errors, f"{errors}\n{context}"
        assert root_text, f"blank screen\n{context}"


@pytest.mark.parametrize("seed", SEEDS)
def test_monkey_mock_ui_never_breaks(page, mock_url, seed):
    run_monkey(page, f"{mock_url}/login", seed, STEPS)


def test_monkey_live_ui_never_breaks(page, live_url):
    # Today's back-office only serves Status and Sign in; the walk still must not break the UI.
    run_monkey(page, f"{live_url}/status", SEEDS[0], max(20, STEPS // 3))
