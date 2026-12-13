import hashlib
import json
import secrets
from contextlib import contextmanager
from pathlib import Path
from typing import Annotated

import mysql.connector as mysql
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, Header, HTTPException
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
        cur.execute("INSERT INTO sessions VALUES (%s,%s,UTC_TIMESTAMP()+INTERVAL 8 HOUR)",
                    (digest("Bearer "+token), row[0]))
        public = json.loads(row[2]) if row[2] else {}
        public = {k:v for k,v in public.items() if not k.startswith("_")}
        return dict(username=username, token=token, preferences=public or None,
                    memory=row[3] or "")


@router.post("/register")
def register(credentials: Credentials):
    return login(credentials, True)


@router.post("/login")
def signin(credentials: Credentials):
    return login(credentials, False)


@router.post("/logout")
def logout(auth: Auth):
    from study import forget
    with database() as cur:
        cur.execute("DELETE FROM sessions WHERE token=%s", (digest(auth),))
    forget(digest(auth))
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
