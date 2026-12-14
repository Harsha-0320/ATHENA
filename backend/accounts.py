import hashlib
import json
import secrets
from contextlib import contextmanager
from pathlib import Path
from typing import Annotated

import mysql.connector as mysql
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, Header, HTTPException, Request, Response
from pydantic import BaseModel, Field, SecretStr

CONFIG = Path(__file__).with_name(".env.mysql")
router = APIRouter(prefix="/api/account")
hasher = PasswordHasher()
dummy = hasher.hash(secrets.token_hex(24))
Auth = Annotated[str, Header(alias="Authorization")]


class Credentials(BaseModel):
    username: str = Field(pattern=r"^[a-zA-Z0-9_]{3,32}$")
    password: SecretStr = Field(min_length=10, max_length=128)


@contextmanager
def database():
    if not CONFIG.exists():
        raise HTTPException(503, "Accounts need local setup. Run backend/setup_accounts.py.")
    try:
        with mysql.connect(**json.loads(CONFIG.read_text()), connection_timeout=4) as db:
            with db.cursor() as cursor:
                yield cursor
            db.commit()
    except mysql.IntegrityError:
        raise HTTPException(409, "Username unavailable.") from None
    except (mysql.Error, OSError, ValueError):
        raise HTTPException(503, "Check the local MySQL connection.") from None


def digest(auth):
    if not auth.startswith("Bearer "):
        raise HTTPException(401, "Sign in again.")
    return hashlib.sha256(auth[7:].encode()).hexdigest()


def identify(cur, auth):
    cur.execute("SELECT u.id,u.username,u.preferences,u.memory FROM users u JOIN sessions s ON s.owner=u.id "
                "WHERE s.token=%s AND s.expires>UTC_TIMESTAMP()", (digest(auth),))
    row = cur.fetchone()
    if not row:
        raise HTTPException(401, "Session expired. Sign in again.")
    return row


def login(credentials, create):
    username = credentials.username.lower()
    password = credentials.password.get_secret_value()
    with database() as cur:
        if create:
            cur.execute("INSERT INTO users(username,password_hash) VALUES (%s,%s)",
                        (username, hasher.hash(password)))
        cur.execute("SELECT id,password_hash,preferences,memory FROM users WHERE username=%s", (username,))
        row = cur.fetchone()
        try:
            hasher.verify(row[1] if row else dummy, password)
        except VerifyMismatchError:
            raise HTTPException(401, "Invalid username or password.") from None
        if not row:
            raise HTTPException(401, "Invalid username or password.")
        token = secrets.token_urlsafe(32)
        cur.execute("DELETE FROM sessions WHERE expires<=UTC_TIMESTAMP()")
        cur.execute("INSERT INTO sessions VALUES (%s,%s,UTC_TIMESTAMP()+INTERVAL 30 DAY)",
                    (digest("Bearer "+token), row[0]))
        return public_account((row[0], username, row[2], row[3]), token)


COOKIE = "athena_session"
PATH = "/api/account"


def public_account(row, token):
    prefs = json.loads(row[2]) if row[2] else {}
    public = {k:v for k,v in prefs.items() if not k.startswith("_")}
    from coaching import summary
    return dict(username=row[1], token=token, preferences=public or None, memory=row[3] or "", progress=summary(prefs))


def remember(result, response):
    if response is not None:
        response.set_cookie(COOKIE, result["token"], max_age=30*86400, path=PATH,
                            httponly=True, samesite="strict")
        response.headers["Cache-Control"] = "no-store"
    return result


@router.post("/session")
def resume(request: Request, response: Response):
    token = request.cookies.get(COOKIE)
    if not token:
        return None
    auth = "Bearer " + token
    try:
        with database() as cur:
            row = identify(cur, auth)
            # Existing app grants allow DELETE and INSERT, not UPDATE on sessions.
            cur.execute("DELETE FROM sessions WHERE token=%s AND expires>UTC_TIMESTAMP()", (digest(auth),))
            if cur.rowcount != 1:
                raise HTTPException(401, "Session expired.")
            cur.execute("INSERT INTO sessions VALUES (%s,%s,UTC_TIMESTAMP()+INTERVAL 30 DAY)",
                        (digest(auth), row[0]))
            return remember(public_account(row, token), response)
    except HTTPException as exc:
        if exc.status_code != 401:
            raise
        response.delete_cookie(COOKIE, path=PATH)
        return None


@router.post("/register")
def register(credentials: Credentials, response: Response = None):
    return remember(login(credentials, True), response)


@router.post("/login")
def signin(credentials: Credentials, response: Response = None):
    return remember(login(credentials, False), response)


@router.post("/logout")
def logout(auth: Auth, response: Response = None):
    from study import forget
    with database() as cur:
        cur.execute("DELETE FROM sessions WHERE token=%s", (digest(auth),))
    forget(digest(auth))
    if response is not None:
        response.delete_cookie(COOKIE, path=PATH)
    return {"ok": True}


def locked_profile(cur, owner):
    cur.execute("SELECT preferences FROM users WHERE id=%s FOR UPDATE", (owner,))
    raw = cur.fetchone()[0]
    return json.loads(raw) if raw else {}


def save_profile(auth, prefs, memory):
    with database() as cur:
        owner = identify(cur, auth)[0]
        profile = locked_profile(cur, owner)
        profile.update(prefs.model_dump())
        cur.execute("UPDATE users SET preferences=%s,memory=%s WHERE id=%s",
                    (json.dumps(profile), memory.strip() or None, owner))
    return {"ok": True}
