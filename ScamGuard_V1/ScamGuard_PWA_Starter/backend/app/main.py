from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from pathlib import Path
from datetime import datetime, timezone, timedelta
import sqlite3, os, re, json, hmac, hashlib, secrets, base64
from .scanner import scan_sms, scan_url, ScanResult

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "scamguard.db"
SECRET_FILE = ROOT / ".auth_secret"
TOKEN_SECRET = os.environ.get("SCAMGUARD_SECRET")
if not TOKEN_SECRET:
    if SECRET_FILE.exists():
        TOKEN_SECRET = SECRET_FILE.read_text(encoding="utf-8").strip()
    else:
        TOKEN_SECRET = secrets.token_urlsafe(48)
        SECRET_FILE.write_text(TOKEN_SECRET, encoding="utf-8")

app = FastAPI(title="ScamGuard API", version="0.2.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1|192\.168\.\d{1,3}\.\d{1,3}|10\.\d{1,3}\.\d{1,3}\.\d{1,3}):5173",
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)
bearer = HTTPBearer(auto_error=False)

def connect():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT NOT NULL, level TEXT NOT NULL, score INTEGER NOT NULL,
            reasons TEXT NOT NULL, advice TEXT NOT NULL, created_at TEXT NOT NULL
        )""")
        cols = [r["name"] for r in conn.execute("PRAGMA table_info(scans)").fetchall()]
        if "user_id" not in cols:
            conn.execute("ALTER TABLE scans ADD COLUMN user_id INTEGER REFERENCES users(id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_scans_user_id ON scans(user_id)")

        conn.execute("""CREATE TABLE IF NOT EXISTS rewards (
            id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
            event_key TEXT NOT NULL, points INTEGER NOT NULL, label TEXT NOT NULL,
            created_at TEXT NOT NULL, UNIQUE(user_id,event_key))""")

def reward_day():
    return datetime.now(timezone(timedelta(hours=7))).date().isoformat()

def award(conn, user_id, key, points, label):
    cur = conn.execute("INSERT OR IGNORE INTO rewards(user_id,event_key,points,label,created_at) VALUES(?,?,?,?,?)",
        (user_id,key,points,label,datetime.now(timezone.utc).isoformat()))
    return points if cur.rowcount else 0

def balance(conn, uid):
    return conn.execute("SELECT COALESCE(SUM(points),0) FROM rewards WHERE user_id=?",(uid,)).fetchone()[0]

def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")

def make_token(user_id: int) -> str:
    now = int(datetime.now(timezone.utc).timestamp())
    header = b64url(json.dumps({"alg":"HS256","typ":"JWT"}, separators=(",",":")).encode())
    payload = b64url(json.dumps({"sub":str(user_id),"iat":now,"exp":now+60*60*24*7}, separators=(",",":")).encode())
    body = f"{header}.{payload}"
    sig = hmac.new(TOKEN_SECRET.encode(), body.encode(), hashlib.sha256).digest()
    return f"{body}.{b64url(sig)}"

def decode_token(token: str) -> int:
    try:
        header, payload, signature = token.split(".")
        body = f"{header}.{payload}"
        expected = b64url(hmac.new(TOKEN_SECRET.encode(), body.encode(), hashlib.sha256).digest())
        if not hmac.compare_digest(signature, expected):
            raise ValueError("signature")
        data = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
        if int(data["exp"]) < int(datetime.now(timezone.utc).timestamp()):
            raise ValueError("expired")
        return int(data["sub"])
    except Exception:
        raise HTTPException(status_code=401, detail="Phiên đăng nhập không hợp lệ hoặc đã hết hạn.")

def current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer)):
    if not credentials:
        raise HTTPException(status_code=401, detail="Vui lòng đăng nhập để tiếp tục.")
    user_id = decode_token(credentials.credentials)
    with connect() as conn:
        user = conn.execute("SELECT id,email,created_at FROM users WHERE id=?", (user_id,)).fetchone()
    if not user:
        raise HTTPException(status_code=401, detail="Tài khoản không tồn tại.")
    return dict(user)

def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310000)
    return "pbkdf2_sha256$310000$" + b64url(salt) + "$" + b64url(digest)

def verify_password(password: str, encoded: str) -> bool:
    try:
        _, rounds, salt, expected = encoded.split("$")
        actual = b64url(hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"),
                         base64.urlsafe_b64decode(salt + "=" * (-len(salt) % 4)), int(rounds)))
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False

class RegisterRequest(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=8, max_length=128)

class LoginRequest(BaseModel):
    email: str
    password: str

class ScanRequest(BaseModel):
    kind: str = Field(pattern="^(SMS|URL)$")
    text: str = Field(min_length=1, max_length=12000)

@app.on_event("startup")
def startup():
    init_db()

@app.get("/api/health")
def health():
    return {"status":"ok","service":"ScamGuard API"}

@app.post("/api/auth/register")
def register(req: RegisterRequest):
    email = req.email.strip().lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise HTTPException(status_code=422, detail="Email không hợp lệ.")
    if len(req.password) < 8:
        raise HTTPException(status_code=422, detail="Mật khẩu phải có ít nhất 8 ký tự.")
    try:
        with connect() as conn:
            cur = conn.execute("INSERT INTO users(email,password_hash,created_at) VALUES(?,?,?)",
                (email, hash_password(req.password), datetime.now(timezone.utc).isoformat()))
            user_id = cur.lastrowid
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="Email này đã được đăng ký.")
    return {"access_token":make_token(user_id),"token_type":"bearer",
            "user":{"id":user_id,"email":email}}

@app.post("/api/auth/login")
def login(req: LoginRequest):
    with connect() as conn:
        user = conn.execute("SELECT id,email,password_hash FROM users WHERE email=? COLLATE NOCASE",
                            (req.email.strip(),)).fetchone()
    if not user or not verify_password(req.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Email hoặc mật khẩu không chính xác.")
    return {"access_token":make_token(user["id"]),"token_type":"bearer",
            "user":{"id":user["id"],"email":user["email"]}}

@app.get("/api/auth/me")
def me(user=Depends(current_user)):
    return user

@app.post("/api/scan")
def scan(req: ScanRequest, user=Depends(current_user)):
    result: ScanResult = scan_sms(req.text) if req.kind == "SMS" else scan_url(req.text)
    created = datetime.now(timezone.utc).isoformat()
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO scans(kind,level,score,reasons,advice,created_at,user_id) VALUES(?,?,?,?,?,?,?)",
            (result.kind,result.level,result.score,"\n".join(result.reasons),result.advice,created,user["id"]))
        scan_id = cur.lastrowid
        digest = hmac.new(TOKEN_SECRET.encode(), " ".join(req.text.strip().lower().split()).encode(), hashlib.sha256).hexdigest()
        points = {"LOW":10,"REVIEW":25,"HIGH":50}.get(result.level,0)
        earned = award(conn,user["id"],f"scan:{reward_day()}:{req.kind}:{digest}",points,f"Kiểm tra {req.kind} – {result.level}") if points and req.text.strip() else 0
    return {"reward_points":earned,"id":scan_id,"kind":result.kind,"level":result.level,"score":result.score,
            "reasons":result.reasons,"advice":result.advice,"created_at":created}

@app.get("/api/history")
def history(limit: int = 50, user=Depends(current_user)):
    limit = max(1,min(limit,100))
    with connect() as conn:
        rows = conn.execute("SELECT id,kind,level,score,reasons,advice,created_at FROM scans WHERE user_id=? ORDER BY id DESC LIMIT ?",
                            (user["id"],limit)).fetchall()
    return [{"id":r["id"],"kind":r["kind"],"level":r["level"],"score":r["score"],
             "reasons":r["reasons"].splitlines(),"advice":r["advice"],"created_at":r["created_at"]} for r in rows]

@app.delete("/api/history")
def clear_history(user=Depends(current_user)):
    with connect() as conn:
        conn.execute("DELETE FROM scans WHERE user_id=?", (user["id"],))
    return {"deleted":True}


@app.get("/api/rewards")
def rewards(user=Depends(current_user)):
    with connect() as conn:
        rows = conn.execute("SELECT id,points,label,created_at FROM rewards WHERE user_id=? ORDER BY id DESC LIMIT 50",(user["id"],)).fetchall()
        today = datetime.fromisoformat(reward_day()).date()
        monday = today - timedelta(days=today.weekday())
        days = [monday + timedelta(days=i) for i in range(7)]
        keys = {r[0] for r in conn.execute("SELECT event_key FROM rewards WHERE user_id=? AND event_key BETWEEN ? AND ?", (user["id"], "login:"+days[0].isoformat(), "login:"+days[-1].isoformat()))}
        week = [{"date": d.isoformat(), "status": "claimed" if "login:"+d.isoformat() in keys else "missed" if d < today else "today" if d == today else "future"} for d in days]
        return {"balance":balance(conn,user["id"]),"events":[dict(r) for r in rows],"daily_claimed":"login:"+today.isoformat() in keys,"week":week}


@app.post("/api/rewards/claim")
def claim_daily(user=Depends(current_user)):
    with connect() as conn:
        earned = award(conn,user["id"],"login:"+reward_day(),50,"Điểm danh hằng ngày")
        return {"earned":earned,"balance":balance(conn,user["id"]),"daily_claimed":True}

class RedeemRequest(BaseModel):
    points: int = Field(ge=1000,le=100000000)

@app.post("/api/rewards/redeem")
def redeem(req: RedeemRequest,user=Depends(current_user)):
    if req.points % 1000:
        raise HTTPException(422,"Chỉ đổi theo bội số 1.000 điểm.")
    with connect() as conn:
        conn.execute("BEGIN IMMEDIATE")
        if balance(conn,user["id"]) < req.points:
            raise HTTPException(400,"Không đủ điểm.")
        award(conn,user["id"],"redeem:"+secrets.token_hex(16),-req.points,"Quy đổi mô phỏng")
        return {"balance":balance(conn,user["id"]),"vnd":req.points,"simulated":True}
