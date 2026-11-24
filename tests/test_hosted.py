import base64
import hashlib
import json
from urllib.parse import parse_qs, urlsplit

import pytest
from authlib.integrations.flask_client import FlaskOAuth2App
from requests import Response
from requests.adapters import HTTPAdapter

from jobcat.database import database
from jobcat.web import create_app

ORIGIN = "https://jobcat.example"
HEADERS = {"X-Forwarded-Proto": "https"}


@pytest.fixture
def hosted_env(tmp_path, monkeypatch):
    mount = tmp_path / "volume"
    mount.mkdir()
    for key, value in {
        "JOBCAT_MODE": "railway",
        "JOBCAT_PUBLIC_URL": ORIGIN,
        "JOBCAT_SECRET_KEY": "a" * 64,
        "JOBCAT_GITHUB_CLIENT_ID": "client",
        "JOBCAT_GITHUB_CLIENT_SECRET": "secret",
        "JOBCAT_GITHUB_USER_ID": "123",
        "JOBCAT_HOME": str(mount / "data"),
        "RAILWAY_VOLUME_MOUNT_PATH": str(mount),
    }.items():
        monkeypatch.setenv(key, value)
    return mount


@pytest.fixture
def client(hosted_env):
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def get(client, path, **kwargs):
    return client.get(path, base_url=ORIGIN, headers=HEADERS, **kwargs)


def post(client, path, **data):
    with client.session_transaction(base_url=ORIGIN) as state:
        data["csrf_token"] = state["csrf"]
    return client.post(path, base_url=ORIGIN, headers=HEADERS, data=data)


def begin_login(client):
    assert get(client, "/login").status_code == 200
    response = post(client, "/login")
    assert response.status_code == 302
    query = parse_qs(urlsplit(response.location).query)
    assert query["redirect_uri"] == [ORIGIN + "/auth/github/callback"]
    assert query["code_challenge_method"] == ["S256"]
    return query["state"][0]


class UserResponse:
    def __init__(self, user_id):
        self.user_id = user_id

    def raise_for_status(self):
        pass

    def json(self):
        return {"id": self.user_id}


def mock_github(monkeypatch, user_id):
    monkeypatch.setattr(FlaskOAuth2App, "fetch_access_token", lambda self, **kw: {"access_token": "temporary"})
    monkeypatch.setattr(FlaskOAuth2App, "get", lambda self, *args, **kw: UserResponse(user_id))


def test_hosted_fails_closed_for_missing_or_unsafe_configuration(hosted_env, monkeypatch, tmp_path):
    monkeypatch.delenv("JOBCAT_SECRET_KEY")
    with pytest.raises(RuntimeError, match="JOBCAT_SECRET_KEY"):
        create_app()
    monkeypatch.setenv("JOBCAT_SECRET_KEY", "a" * 64)
    monkeypatch.setenv("JOBCAT_HOME", str(tmp_path / "outside"))
    with pytest.raises(RuntimeError, match="inside the Railway volume"):
        create_app()
    monkeypatch.setenv("JOBCAT_HOME", str(hosted_env))
    monkeypatch.setenv("JOBCAT_PUBLIC_URL", "http://jobcat.example")
    with pytest.raises(RuntimeError, match="HTTPS origin"):
        create_app()


def test_railway_does_not_start_in_local_mode(monkeypatch):
    monkeypatch.setenv("RAILWAY_ENVIRONMENT_ID", "environment")
    monkeypatch.delenv("JOBCAT_MODE", raising=False)
    with pytest.raises(RuntimeError, match="JOBCAT_MODE=railway"):
        create_app()


def test_hosted_access_health_csrf_and_cookie(client):
    assert get(client, "/").location.endswith("/login")
    assert client.get("/", base_url=ORIGIN).status_code == 403
    assert client.get("/", base_url="https://evil.example", headers=HEADERS).status_code == 403
    assert client.get("/health", base_url="http://healthcheck.railway.app").status_code == 200
    assert get(client, "/health").status_code == 302
    response = get(client, "/login")
    cookie = response.headers["Set-Cookie"]
    assert "__Host-jobcat=" in cookie and "Secure" in cookie and "HttpOnly" in cookie and "SameSite=Lax" in cookie
    assert response.headers["Strict-Transport-Security"]
    assert client.post("/login", base_url=ORIGIN, headers=HEADERS).status_code == 403
    with client.session_transaction(base_url=ORIGIN) as state:
        csrf = state["csrf"]
    assert client.post(
        "/login", base_url=ORIGIN, headers={**HEADERS, "Origin": "https://evil.example"},
        data={"csrf_token": csrf},
    ).status_code == 403


def test_github_state_identity_session_and_logout(client, hosted_env, monkeypatch):
    mock_github(monkeypatch, 999)
    state = begin_login(client)
    assert get(client, "/auth/github/callback?code=x&state=wrong").status_code == 403
    assert get(client, f"/auth/github/callback?code=x&state={state}").status_code == 403
    assert get(client, "/").location.endswith("/login")
    mock_github(monkeypatch, 123)
    state = begin_login(client)
    assert get(client, f"/auth/github/callback?code=x&state={state}").location.endswith("/")
    assert get(client, "/").status_code == 200
    with database() as conn:
        assert conn.execute("SELECT COUNT(*) FROM hosted_sessions").fetchone()[0] == 1
    cookie = client.get_cookie("__Host-jobcat", domain="jobcat.example").value
    # A new worker with the same configuration and volume accepts the session.
    other = create_app().test_client()
    other.set_cookie("__Host-jobcat", cookie, domain="jobcat.example")
    assert get(other, "/").status_code == 200
    state = begin_login(client)
    assert get(client, f"/auth/github/callback?code=x&state={state}").status_code == 302
    assert get(other, "/").location.endswith("/login")
    other.set_cookie(
        "__Host-jobcat", client.get_cookie("__Host-jobcat", domain="jobcat.example").value,
        domain="jobcat.example",
    )
    assert get(other, "/").status_code == 200
    assert get(client, "/").status_code == 200
    assert post(client, "/logout").status_code == 302
    assert get(other, "/").location.endswith("/login")
    assert get(client, f"/auth/github/callback?code=x&state={state}").status_code == 403


def test_expired_session_is_rejected(client, monkeypatch):
    mock_github(monkeypatch, 123)
    state = begin_login(client)
    get(client, f"/auth/github/callback?code=x&state={state}")
    with database() as conn:
        conn.execute("UPDATE hosted_sessions SET expires_at = 0")
    assert get(client, "/").location.endswith("/login")


def test_real_oauth_exchange_sends_pkce_and_keeps_token_out_of_cookie(client, monkeypatch):
    requests_seen = []

    def send(_adapter, request, **kwargs):
        requests_seen.append(request)
        response = Response()
        response.status_code = 200
        response.headers["Content-Type"] = "application/json"
        response._content = json.dumps(
            {"access_token": "sensitive-access-token", "token_type": "bearer"}
            if request.url == "https://github.com/login/oauth/access_token" else {"id": 123}
        ).encode()
        return response

    monkeypatch.setattr(HTTPAdapter, "send", send)
    get(client, "/login")
    response = post(client, "/login")
    auth = parse_qs(urlsplit(response.location).query)
    result = get(client, f"/auth/github/callback?code=example&state={auth['state'][0]}")
    assert result.status_code == 302
    token_request, user_request = requests_seen
    form = parse_qs(token_request.body)
    assert form["client_id"] == ["client"] and form["client_secret"] == ["secret"]
    challenge = base64.urlsafe_b64encode(
        hashlib.sha256(form["code_verifier"][0].encode()).digest()
    ).rstrip(b"=").decode()
    assert auth["code_challenge"] == [challenge]
    assert user_request.url == "https://api.github.com/user"
    assert user_request.headers["Authorization"] == "Bearer sensitive-access-token"
    with client.session_transaction(base_url=ORIGIN) as state:
        assert "sensitive-access-token" not in repr(dict(state))
