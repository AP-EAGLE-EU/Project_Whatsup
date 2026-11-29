"""Requirement tests — configuration, containers and dependencies (static, repository files).

Known gaps are written as strict xfail: the suite stays green while the gap is open, and turns
red the day the gap is fixed, so its status in cyber_requirements.md gets updated.
"""

import json
import re

import pytest
import yaml

from repo_helpers import REPO, read

pytestmark = pytest.mark.requirements

NGINX = read("src/frontend/nginx.conf")
COMPOSE = yaml.safe_load(read("compose.yaml"))
DOCKERFILES = ["src/backend/Dockerfile", "src/frontend/Dockerfile", "infrastructure/database/Dockerfile"]


# --- SR-CONF-01 / SR-CONF-02: edge headers and banners --------------------------------------

def test_sr_conf_01_csp_is_strict():
    csp = re.search(r'Content-Security-Policy\s+"([^"]+)"', NGINX)
    assert csp, "no CSP header in nginx.conf"
    policy = csp.group(1)
    assert "default-src 'self'" in policy
    assert "frame-ancestors 'none'" in policy
    assert "unsafe-inline" not in policy and "unsafe-eval" not in policy


def test_sr_conf_01_baseline_headers_are_configured():
    assert re.search(r"add_header\s+X-Content-Type-Options\s+nosniff", NGINX)
    assert re.search(r"add_header\s+Referrer-Policy\s+strict-origin-when-cross-origin", NGINX)


def test_sr_conf_02_server_tokens_off():
    assert re.search(r"server_tokens\s+off;", NGINX)


# --- SR-CONF-03: no secrets in the repository -----------------------------------------------

def test_sr_conf_03_env_files_are_ignored():
    ignore = read(".gitignore").splitlines()
    assert ".env" in ignore and ".env.*" in ignore and "!.env.example" in ignore


def test_sr_conf_03_compose_refuses_to_start_without_secrets():
    database_env = COMPOSE["services"]["database"]["environment"]
    for key in ("MYSQL_PASSWORD", "MYSQL_ROOT_PASSWORD"):
        assert re.fullmatch(r"\$\{\w+:\?.+\}", database_env[key]), f"{key} must use ${{VAR:?message}}"


# --- SR-CONF-04 / SR-CONF-06 / SR-ERR-02: containers -----------------------------------------

def _from_images(dockerfile: str) -> list:
    stages, images = set(), []
    for line in read(dockerfile).splitlines():
        match = re.match(r"\s*FROM\s+(\S+)(?:\s+AS\s+(\S+))?", line, re.I)
        if match:
            image, stage = match.groups()
            if image not in stages:
                images.append(image)
            if stage:
                stages.add(stage)
    return images


@pytest.mark.parametrize("dockerfile", DOCKERFILES + ["test/Dockerfile"])
def test_sr_conf_04_base_images_are_pinned_by_tag(dockerfile):
    for image in _from_images(dockerfile):
        assert ":" in image.split("/")[-1], f"{dockerfile}: {image} has no tag"
        assert not image.endswith(":latest"), f"{dockerfile}: {image} uses latest"


def test_sr_conf_04_runtime_containers_are_not_root():
    backend = read("src/backend/Dockerfile")
    assert re.search(r"^USER app$", backend, re.M), "backend must run as user app"
    assert "nginx-unprivileged" in read("src/frontend/Dockerfile")


def test_sr_conf_06_runtime_targets_have_no_dev_tools():
    backend = read("src/backend/Dockerfile")
    runtime = backend.split("AS runtime", 1)[1]
    assert "--reload" not in runtime
    frontend_runtime = read("src/frontend/Dockerfile").split("AS runtime", 1)[1]
    assert "npm" not in frontend_runtime and "vite" not in frontend_runtime


# --- SR-CONF-05: only the edge is published, on loopback -------------------------------------

def test_sr_conf_05_only_the_frontend_publishes_a_port_on_loopback():
    published = {name: svc.get("ports", []) for name, svc in COMPOSE["services"].items() if svc.get("ports")}
    always_on = [name for name in published if not COMPOSE["services"][name].get("profiles")]
    assert always_on == ["frontend"], "only the front door is published in the default stack"
    # Developer tools (phpMyAdmin, profile "devtools") may publish too, but only on loopback.
    assert all(str(port).startswith("127.0.0.1:") for ports in published.values() for port in ports)


def test_sr_conf_05_database_sits_on_an_internal_network_only():
    assert COMPOSE["networks"]["data"]["internal"] is True
    assert COMPOSE["services"]["database"]["networks"] == ["data"]


def test_sr_conf_05_test_overlay_also_binds_loopback():
    overlay = yaml.safe_load(read("test/compose.test.yaml"))
    ports = [port for svc in overlay["services"].values() for port in svc.get("ports", [])]
    assert all(str(port).startswith("127.0.0.1:") for port in ports)


# --- SR-DEP-01 / SR-DEP-03: dependencies ----------------------------------------------------

@pytest.mark.parametrize("manifest", ["package.json", "src/frontend/package.json"])
def test_sr_dep_01_npm_versions_are_exact(manifest):
    data = json.loads(read(manifest))
    deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
    loose = {name: version for name, version in deps.items() if not re.fullmatch(r"\d+\.\d+\.\d+", version)}
    assert not loose, f"{manifest}: loose versions {loose}"
    lock = REPO / manifest.replace("package.json", "package-lock.json")
    assert lock.is_file(), f"missing lock file next to {manifest}"


@pytest.mark.parametrize(
    "requirements", ["src/backend/requirements.txt", "src/backend/requirements-dev.txt", "test/requirements.txt"]
)
def test_sr_dep_01_python_versions_are_exact(requirements):
    for line in read(requirements).splitlines():
        line = line.strip()
        if line and not line.startswith(("#", "-r")):
            assert re.fullmatch(r"[A-Za-z0-9_.\[\]-]+==[\w.]+", line), f"{requirements}: {line}"


def test_sr_dep_03_runtimes_are_supported_versions():
    images = [image for dockerfile in DOCKERFILES for image in _from_images(dockerfile)]
    expected = {"python:3.13-slim", "node:22-alpine", "nginxinc/nginx-unprivileged:stable-alpine", "mysql:8.4"}
    assert set(images) == expected, f"runtime images changed: {images} — check they are supported (SR-DEP-03)"


# --- SR-AUTH-01: password policy in the front and the mock -----------------------------------

def test_sr_auth_01_minimum_password_length_is_12():
    # No self-registration: accounts are created by an org admin or changed by their owner,
    # and the server refuses any new password shorter than 12 characters.
    assert re.search(r"new_password: str = Field\(min_length=12, max_length=128\)", read("src/backend/app/views/auth.py"))
    assert re.search(r"password: str = Field\(min_length=12, max_length=128\)", read("src/backend/app/views/admin.py"))


# --- Known gaps (strict xfail) ---------------------------------------------------------------

@pytest.mark.xfail(strict=True, reason="SR-AC-05 gap: the backend still serves FastAPI docs; the cyber edge blocks them")
def test_sr_ac_05_framework_docs_are_disabled():
    main = read("src/backend/app/main.py")
    assert not re.search(r'docs_url="/', main) and not re.search(r'openapi_url="/', main)


@pytest.mark.xfail(strict=True, reason="SR-COMM-01: the development front is plain HTTP; TLS is at the cyber edge (test_req_cyber)")
def test_sr_comm_01_nginx_terminates_tls():
    assert re.search(r"listen\s+\d+\s+ssl", NGINX)
