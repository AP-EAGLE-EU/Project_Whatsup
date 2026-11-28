"""Requirement tests — what the built application actually serves (live and mock builds)."""

import re

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.requirements


def _index_and_scripts(http, base_url):
    index = http.get(f"{base_url}/").text
    scripts = re.findall(r'src="(/assets/[^"]+\.js)"', index)
    return index, scripts


def test_sr_fe_06_live_bundle_contains_no_mock_code(http, live_url):
    index, scripts = _index_and_scripts(http, live_url)
    bodies = [http.get(f"{live_url}{src}").text for src in scripts]
    # Also follow the lazily imported chunks referenced by the entry bundle.
    for chunk in set(re.findall(r'"(?:\./|/assets/)?([\w-]+\.js)"', "".join(bodies))):
        response = http.get(f"{live_url}/assets/{chunk}")
        if response.status_code == 200:
            bodies.append(response.text)
    joined = "\n".join(bodies)
    assert scripts, "no script in index.html"
    assert "demo-password-2026" not in joined
    assert "whatsup-mock-data" not in joined


def test_sr_fe_02_index_has_no_inline_script_or_style(http, live_url):
    index, _ = _index_and_scripts(http, live_url)
    for tag in re.findall(r"<script\b[^>]*>", index):
        assert "src=" in tag, f"inline script: {tag}"
    assert "<style" not in index
    assert not re.search(r"\sstyle\s*=", index)


def test_sr_conf_01_headers_are_served(http, live_url):
    page_headers = http.get(f"{live_url}/").headers
    csp = page_headers.get("content-security-policy", "")
    assert "default-src 'self'" in csp and "frame-ancestors 'none'" in csp
    assert "unsafe-inline" not in csp and "unsafe-eval" not in csp
    api_headers = http.get(f"{live_url}/api/health").headers
    assert api_headers.get("x-content-type-options") == "nosniff"


def test_sr_conf_02_no_version_in_server_banner(http, live_url):
    for path in ("/", "/api/health"):
        server = http.get(f"{live_url}{path}").headers.get("server", "")
        assert not re.search(r"\d", server), f"{path}: version leaked in Server header: {server!r}"


def test_sr_err_01_unknown_api_route_gives_a_short_safe_error(http, live_url):
    response = http.get(f"{live_url}/api/this-route-does-not-exist")

    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}
    assert "Traceback" not in response.text


def test_sr_auth_01_registration_requires_12_characters(page, mock_url):
    page.goto(f"{mock_url}/register")
    page.get_by_label("Username").fill("erin")
    page.get_by_label("Display name").fill("Erin Test")
    page.get_by_label("Password", exact=True).fill("elevenchars")  # 11 characters
    expect(page.get_by_text("The password must contain at least 12 characters.")).to_be_visible()
    expect(page.get_by_role("button", name="Create account")).to_be_disabled()

    page.get_by_label("Password", exact=True).fill("twelve chars")  # 12 characters, spaces allowed
    page.get_by_label("Confirm password").fill("twelve chars")
    page.get_by_role("button", name="Create account").click()
    expect(page.get_by_text("Account created. You can sign in.")).to_be_visible()
