import hashlib, hmac, json, time, os
from typing import Optional
from pydantic import BaseModel, EmailStr, field_validator
from fastapi import Request, HTTPException
from fastapi.responses import RedirectResponse

# ── Secret key (change this in production!) ────────────────────────────────────
SECRET_KEY = os.environ.get("CMC_SECRET", "carewell-cmc-secret-key-2024-change-me")
SESSION_EXPIRE = 60 * 60 * 8  # 8 hours

# ── Pydantic Models ────────────────────────────────────────────────────────────
class UserSignup(BaseModel):
    full_name: str
    email: str
    username: str
    password: str
    confirm_password: str
    role: str = "user"

    @field_validator("username")
    @classmethod
    def username_alphanum(cls, v):
        if not v.replace("_", "").replace("-", "").isalnum():
            raise ValueError("Username must be alphanumeric")
        if len(v) < 3:
            raise ValueError("Username must be at least 3 characters")
        return v.lower()

    @field_validator("password")
    @classmethod
    def password_strength(cls, v):
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters")
        return v

    @field_validator("full_name")
    @classmethod
    def name_not_empty(cls, v):
        if not v.strip():
            raise ValueError("Full name is required")
        return v.strip()


class UserLogin(BaseModel):
    username: str
    password: str


class UserInDB(BaseModel):
    id: str
    full_name: str
    email: str
    username: str
    password_hash: str
    role: str = "user"   # "admin" or "user"
    created: str


# ── Password hashing (no bcrypt dependency issues) ─────────────────────────────
def hash_password(password: str) -> str:
    salt = os.urandom(16).hex()
    h = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 260000)
    return f"{salt}${h.hex()}"

def verify_password(password: str, password_hash: str) -> bool:
    try:
        salt, h = password_hash.split("$")
        new_h = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 260000)
        return hmac.compare_digest(h, new_h.hex())
    except Exception:
        return False


# ── Session cookie (signed, tamper-proof) ─────────────────────────────────────
def _sign(data: str) -> str:
    sig = hmac.new(SECRET_KEY.encode(), data.encode(), hashlib.sha256).hexdigest()
    return f"{data}.{sig}"

def _unsign(token: str) -> Optional[str]:
    try:
        data, sig = token.rsplit(".", 1)
        expected = hmac.new(SECRET_KEY.encode(), data.encode(), hashlib.sha256).hexdigest()
        if hmac.compare_digest(sig, expected):
            return data
    except Exception:
        pass
    return None

def create_session_cookie(user: dict) -> str:
    payload = json.dumps({
        "uid": user["id"],
        "username": user["username"],
        "role": user["role"],
        "exp": int(time.time()) + SESSION_EXPIRE
    }, separators=(",", ":"))
    import base64
    encoded = base64.urlsafe_b64encode(payload.encode()).decode()
    return _sign(encoded)

def decode_session_cookie(token: str) -> Optional[dict]:
    try:
        import base64
        data = _unsign(token)
        if not data:
            return None
        payload = json.loads(base64.urlsafe_b64decode(data.encode()).decode())
        if payload.get("exp", 0) < time.time():
            return None
        return payload
    except Exception:
        return None


# ── Get current user from request ─────────────────────────────────────────────
def get_current_user(request: Request) -> Optional[dict]:
    token = request.cookies.get("cmc_session")
    if not token:
        return None
    return decode_session_cookie(token)

def require_login(request: Request) -> dict:
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=307, headers={"Location": "/login"})
    return user

def require_admin(request: Request) -> dict:
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=307, headers={"Location": "/login"})
    if user.get("role") != "admin":
        raise HTTPException(status_code=303, headers={"Location": "/dashboard"})
    return user
