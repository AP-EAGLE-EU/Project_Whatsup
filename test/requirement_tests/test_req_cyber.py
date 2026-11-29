"""Requirement tests — the cyber profile's configuration says what the requirements say (static).

Story CY: SR-CONF-07 (nftables firewall), SR-AUTH-08 (Fail2ban), SR-FILE-05 (ClamAV),
SR-COMM-01…03 (TLS at the edge), SR-AC-05 (docs not reachable), SR-CONF-04/05 (containers).
Reads repository files only, so it runs in every suite (no cyber stack needed).
"""

import re

import pytest
import yaml

from repo_helpers import REPO, read, rules

pytestmark = pytest.mark.requirements


class ComposeLoader(yaml.SafeLoader):
    """SafeLoader that understands Compose's merge tags (!reset, !override)."""


ComposeLoader.add_constructor("!reset", lambda loader, node: None)
ComposeLoader.add_multi_constructor(
    "!override",
    lambda loader, suffix, node: loader.construct_sequence(node)
    if isinstance(node, yaml.SequenceNode)
    else loader.construct_mapping(node)
    if isinstance(node, yaml.MappingNode)
    else loader.construct_scalar(node),
)


def _text(relative: str) -> str:
    path = REPO / relative
    assert path.is_file(), f"missing {relative} (story CY)"
    return path.read_text(encoding="utf-8")


def _overlay() -> dict:
    return yaml.load(_text("compose.cyber.yaml"), Loader=ComposeLoader)


def _service(name: str) -> dict:
    services = _overlay()["services"]
    assert name in services, f"compose.cyber.yaml has no service {name!r}"
    return services[name]


# --- Scope: the hooks and the coding-rule tests also cover the new files ----------------------

def test_cyber_files_are_in_the_coding_rule_scope():
    cr = rules()
    for relative in ("compose.cyber.yaml", "test/compose.cyber.test.yaml", "infrastructure/edge/nginx.conf",
                     "infrastructure/edge/Dockerfile", "infrastructure/guard/Dockerfile"):
        assert cr.in_scope(relative), f"{relative} is not scanned by the coding rules"


# --- SR-CONF-05 / SR-CONF-07: only the edge is published, and only 80/443 ---------------------

def test_sr_conf_07_only_the_edge_publishes_ports_80_and_443_on_loopback():
    services = _overlay()["services"]
    published = {name: svc["ports"] for name, svc in services.items() if svc.get("ports")}
    assert list(published) == ["edge"]
    for port in published["edge"]:
        assert re.fullmatch(r"127\.0\.0\.1:\$\{EDGE_HTTPS?_PORT:-\d+\}:(80|443)", str(port)), port
    assert "ports" in services["frontend"] and services["frontend"]["ports"] is None, "frontend: ports: !reset []"


def test_sr_conf_07_firewall_ruleset_is_default_deny_with_80_and_443_only():
    ruleset = _text("infrastructure/guard/edge-firewall.nft")
    input_chain = ruleset.split("chain input", 1)[1].split("chain ", 1)[0]
    assert re.search(r"policy drop;", input_chain)
    accepts = [line.strip() for line in input_chain.splitlines() if "dport" in line and "accept" in line]
    assert accepts and len(accepts) == 1 and accepts[0].startswith("tcp dport { 80, 443 }"), accepts


def test_sr_conf_07_guard_shares_the_edge_network_with_minimal_privileges():
    guard = _service("guard")
    assert guard.get("network_mode") == "service:edge"
    assert guard.get("cap_drop") == ["ALL"]
    assert set(guard.get("cap_add", [])) <= {"NET_ADMIN", "NET_RAW"}
    assert not guard.get("privileged")
    assert "no-new-privileges:true" in guard.get("security_opt", [])


# --- SR-AUTH-08: Fail2ban jail and filter ------------------------------------------------------

def test_sr_auth_08_jail_bans_10_failures_in_5_minutes_for_10_minutes():
    jail = _text("infrastructure/guard/jail.d/whatsup.local")
    section = jail.split("[whatsup-login]", 1)[1]
    settings = dict(re.findall(r"^\s*(\w+)\s*=\s*(.+?)\s*$", section, re.M))
    assert settings["enabled"] == "true"
    assert settings["maxretry"] == "10"
    assert settings["findtime"] in ("300", "5m")
    assert settings["bantime"] in ("600", "10m")
    assert settings["logpath"] == "/var/log/edge/access.log"
    assert settings["port"] == "http,https"


def test_sr_auth_08_filter_targets_refused_logins():
    failregex = _text("infrastructure/guard/filter.d/whatsup-login.conf")
    assert "<HOST>" in failregex
    assert "/api/auth/login" in failregex
    assert re.search(r"401\|403\|429", failregex)


# --- SR-COMM-01…03, SR-CONF-01/02, SR-AC-05: the edge nginx -----------------------------------

EDGE = "infrastructure/edge/nginx.conf"


def test_sr_comm_01_edge_terminates_tls_on_443():
    conf = _text(EDGE)
    assert re.search(r"listen\s+443\s+ssl", conf)
    assert re.search(r"ssl_certificate\s+/etc/nginx/tls/edge\.crt;", conf)


def test_sr_comm_02_only_tls_1_2_and_1_3():
    protocols = re.findall(r"ssl_protocols\s+([^;]+);", _text(EDGE))
    assert protocols == ["TLSv1.2 TLSv1.3"]


def test_sr_comm_03_http_redirects_to_https_and_hsts_is_sent():
    conf = _text(EDGE)
    assert re.search(r"listen\s+80\b", conf)
    assert re.search(r"return\s+301\s+https://\$host\$request_uri;", conf)
    assert re.search(r'add_header\s+Strict-Transport-Security\s+"max-age=\d{8,}', conf)


def test_sr_conf_01_edge_keeps_the_application_security_headers():
    edge, front = _text(EDGE), read("src/frontend/nginx.conf")
    csp = re.compile(r'Content-Security-Policy\s+"([^"]+)"')
    assert csp.findall(edge) and set(csp.findall(edge)) == set(csp.findall(front)), "edge CSP must match the front's"
    for header in ("X-Content-Type-Options nosniff", "Referrer-Policy strict-origin-when-cross-origin",
                   "X-Frame-Options DENY"):
        assert f"add_header {header}" in edge, header
    assert re.search(r"server_tokens\s+off;", edge)


def test_sr_ac_05_edge_blocks_framework_docs():
    conf = _text(EDGE)
    assert re.search(r"location\s+(=|\^~)\s+/api/docs\s*\{\s*return\s+404;", conf)
    assert re.search(r"location\s+=\s+/api/openapi\.json\s*\{\s*return\s+404;", conf)


def test_sr_auth_08_edge_writes_the_access_log_fail2ban_reads():
    conf = _text(EDGE)
    assert re.search(r"access_log\s+/var/log/edge/access\.log\s+combined;", conf)
    assert re.search(r"proxy_set_header\s+X-Real-IP\s+\$remote_addr;", conf)


# --- SR-FILE-05: ClamAV wiring -----------------------------------------------------------------

def test_sr_file_05_clamav_image_is_pinned_and_on_an_internal_scan_network():
    overlay = _overlay()
    clamav = overlay["services"]["clamav"]
    assert re.fullmatch(r"clamav/clamav:\d+\.\d+\.\d+", clamav["image"]), clamav["image"]
    assert "scan" in clamav["networks"]
    assert overlay["networks"]["scan"]["internal"] is True


def test_sr_file_05_backend_must_scan_and_fails_closed():
    backend = _service("backend")
    environment = backend["environment"]
    assert environment["CLAMAV_HOST"] == "clamav"
    assert environment["MALWARE_SCAN_REQUIRED"] == "true"
    assert environment["SESSION_COOKIE_SECURE"] == "true", "cookies are Secure once TLS is on (SR-SESS-02)"
    assert "scan" in backend["networks"]


@pytest.mark.parametrize("function", ["store_attachment", "store_avatar"])
def test_sr_file_05_uploads_are_scanned_before_they_are_written(function):
    source = read("src/backend/app/services/file_storage.py")
    body = source.split(f"def {function}(", 1)[1].split("\ndef ", 1)[0]
    assert "_scan_for_malware(" in body, f"{function} does not call the scanner"
    assert body.index("_scan_for_malware(") < body.index("_write_file("), f"{function} writes before scanning"


# --- SR-CONF-04: new images pinned, edge non-root ----------------------------------------------

@pytest.mark.parametrize("dockerfile", ["infrastructure/edge/Dockerfile", "infrastructure/guard/Dockerfile"])
def test_sr_conf_04_cyber_images_are_pinned(dockerfile):
    for image in re.findall(r"^\s*FROM\s+(\S+)", _text(dockerfile), re.M | re.I):
        assert ":" in image.split("/")[-1] and not image.endswith(":latest"), f"{dockerfile}: {image}"


def test_sr_conf_04_edge_runs_unprivileged():
    assert "nginxinc/nginx-unprivileged:" in _text("infrastructure/edge/Dockerfile")
    assert "no-new-privileges:true" in _service("edge").get("security_opt", [])
