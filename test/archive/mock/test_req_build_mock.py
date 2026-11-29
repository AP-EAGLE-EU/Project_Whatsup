"""Archived with the mock front (it used the mock registration screen). Not collected."""

from playwright.sync_api import expect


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
