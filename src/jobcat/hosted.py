"""Single-user Railway deployment configuration and GitHub sign-in."""

import hashlib
import os
import secrets
import time
from datetime import timedelta
from pathlib import Path
from urllib.parse import urlsplit

from flask import abort, redirect, render_template, request, session, url_for

from .database import database

SESSION_SECONDS = 12 * 60 * 60


def configure_hosted(app):
    # Import hosted dependencies only when explicitly enabled.
    from authlib.integrations.flask_client import OAuth
    from authlib.integrations.base_client import OAuthError
    from requests.exceptions import RequestException

    required = ("JOBCAT_PUBLIC_URL", "JOBCAT_SECRET_KEY", "JOBCAT_GITHUB_CLIENT_ID",
                "JOBCAT_GITHUB_CLIENT_SECRET", "JOBCAT_GITHUB_USER_ID",
                "JOBCAT_HOME", "RAILWAY_VOLUME_MOUNT_PATH")
    values = {name: os.environ.get(name, "") for name in required}
    missing = [name for name, value in values.items() if not value]
    if missing:
        raise RuntimeError("Missing hosted configuration: " + ", ".join(missing))

    public_url = values["JOBCAT_PUBLIC_URL"]
    parts = urlsplit(public_url)
    if (parts.scheme != "https" or not parts.hostname or parts.username is not None
            or parts.password is not None or parts.path or parts.query or parts.fragment
            or public_url != f"https://{parts.netloc}" or parts.netloc != parts.netloc.lower()):
        raise RuntimeError("JOBCAT_PUBLIC_URL must be an HTTPS origin without a trailing slash.")
    try:
        if parts.port is not None and not 1 <= parts.port <= 65535:
            raise RuntimeError("Invalid public URL port.")
    except ValueError as exc:
        raise RuntimeError("Invalid public URL port.") from exc
    if len(values["JOBCAT_SECRET_KEY"]) < 32:
        raise RuntimeError("JOBCAT_SECRET_KEY must contain at least 32 characters.")
    if not values["JOBCAT_GITHUB_USER_ID"].isascii() or not values["JOBCAT_GITHUB_USER_ID"].isdigit():
        raise RuntimeError("JOBCAT_GITHUB_USER_ID must be a numeric GitHub user ID.")
    mount = Path(values["RAILWAY_VOLUME_MOUNT_PATH"])
    home = Path(values["JOBCAT_HOME"])
    if not mount.is_absolute() or not mount.is_dir() or not home.is_absolute():
        raise RuntimeError("A Railway volume and absolute JOBCAT_HOME are required.")
    if not home.resolve().is_relative_to(mount.resolve()):
        raise RuntimeError("JOBCAT_HOME must be inside the Railway volume.")

    app.secret_key = values["JOBCAT_SECRET_KEY"]
    app.config.update(
        SESSION_COOKIE_SECURE=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_NAME="__Host-jobcat",
        PERMANENT_SESSION_LIFETIME=timedelta(seconds=SESSION_SECONDS),
        SESSION_REFRESH_EACH_REQUEST=False,
    )
    oauth = OAuth(app)
    github = oauth.register(
        name="github",
        client_id=values["JOBCAT_GITHUB_CLIENT_ID"],
        client_secret=values["JOBCAT_GITHUB_CLIENT_SECRET"],
        authorize_url="https://github.com/login/oauth/authorize",
        access_token_url="https://github.com/login/oauth/access_token",  # nosec B106
        api_base_url="https://api.github.com/",
        client_kwargs={
            "default_timeout": 10, "code_challenge_method": "S256",
            "token_endpoint_auth_method": "client_secret_post",  # nosec B105
        },
    )

    with database() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS hosted_sessions (
            token_hash TEXT PRIMARY KEY, expires_at INTEGER NOT NULL
        )""")

    def token_hash(token):
        return hashlib.sha256(token.encode("ascii")).hexdigest()

    @app.before_request
    def hosted_access():
        if request.path == "/health" and request.method == "GET" and request.host == "healthcheck.railway.app":
            return None
        if request.host != parts.netloc or request.headers.get("X-Forwarded-Proto") != "https":
            abort(403)
        if request.endpoint in {"login", "start_login", "github_callback", "static"}:
            return None
        token = session.get("hosted_session")
        if not isinstance(token, str) or not token.isascii():
            return redirect(url_for("login"))
        with database() as conn:
            valid = conn.execute(
                "SELECT 1 FROM hosted_sessions WHERE token_hash = ? AND expires_at > ?",
                (token_hash(token), int(time.time())),
            ).fetchone()
        if not valid:
            session.clear()
            return redirect(url_for("login"))

    @app.get("/health")
    def health():
        if request.host != "healthcheck.railway.app":
            abort(404)
        with database() as conn:
            conn.execute("SELECT 1").fetchone()
        return "", 200

    @app.get("/login")
    def login():
        return render_template("login.html")

    @app.post("/login")
    def start_login():
        return github.authorize_redirect(f"{public_url}/auth/github/callback")

    @app.get("/auth/github/callback")
    def github_callback():
        try:
            token = github.authorize_access_token()
            response = github.get("user", token=token, timeout=10)
            response.raise_for_status()
            user = response.json()
        except (OAuthError, RequestException, ValueError):
            app.logger.warning("GitHub sign-in failed")
            abort(403)
        if not isinstance(user, dict) or type(user.get("id")) is not int or str(user["id"]) != values["JOBCAT_GITHUB_USER_ID"]:
            abort(403)
        previous_token = session.get("hosted_session")
        session_token = secrets.token_urlsafe(32)
        with database() as conn:
            conn.execute("DELETE FROM hosted_sessions WHERE expires_at <= ?", (int(time.time()),))
            if isinstance(previous_token, str) and previous_token.isascii():
                conn.execute("DELETE FROM hosted_sessions WHERE token_hash = ?", (token_hash(previous_token),))
            conn.execute(
                "INSERT INTO hosted_sessions (token_hash, expires_at) VALUES (?, ?)",
                (token_hash(session_token), int(time.time()) + SESSION_SECONDS),
            )
        session.clear()
        session.permanent = True
        session["hosted_session"] = session_token
        return redirect(url_for("home"))

    @app.post("/logout")
    def logout():
        token = session.get("hosted_session")
        if isinstance(token, str) and token.isascii():
            with database() as conn:
                conn.execute("DELETE FROM hosted_sessions WHERE token_hash = ?", (token_hash(token),))
        session.clear()
        return redirect(url_for("login"))

    return public_url
