import csv, io, json, sqlite3, hashlib, secrets, re, os, urllib.request, urllib.error
from pathlib import Path
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, UploadFile, File, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl
from backend.scanner import scan_url

ROOT=Path(__file__).resolve().parent.parent
DB=ROOT/"fraudurl_history.db"
app=FastAPI(title="FraudURL Local Security API")
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:3000","http://127.0.0.1:3000"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])

def db():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def init():
    with db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, email TEXT UNIQUE NOT NULL, salt TEXT NOT NULL, password_hash TEXT NOT NULL, created_at TEXT NOT NULL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,user_id INTEGER NOT NULL,created_at TEXT NOT NULL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS scans(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER,url TEXT NOT NULL,verdict TEXT,probability REAL,domain TEXT,reasons TEXT,created_at TEXT,source TEXT DEFAULT 'URL')""")
        c.execute("""CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY AUTOINCREMENT,scan_id INTEGER,user_id INTEGER,note TEXT,created_at TEXT)""")
        # Migrate the earlier local dashboard database without deleting its scan records.
        columns={r[1] for r in c.execute("PRAGMA table_info(scans)").fetchall()}
        if "user_id" not in columns: c.execute("ALTER TABLE scans ADD COLUMN user_id INTEGER")
        if "source" not in columns: c.execute("ALTER TABLE scans ADD COLUMN source TEXT DEFAULT 'URL'")
init()
def pw_hash(password,salt): return hashlib.pbkdf2_hmac("sha256",password.encode(),bytes.fromhex(salt),240000).hex()
def current_user(authorization):
    if not authorization or not authorization.startswith("Bearer "): return None
    token=authorization[7:]
    with db() as c: row=c.execute("SELECT user_id FROM sessions WHERE token=?",(token,)).fetchone()
    return row["user_id"] if row else None
def save_scan(user_id,url,result,source="URL"):
    with db() as c:
        cur=c.execute("INSERT INTO scans(user_id,url,verdict,probability,domain,reasons,created_at,source) VALUES(?,?,?,?,?,?,?,?)",
        (user_id,url,result.get("fraud_verdict","REVIEW"),result.get("fraud_probability"),result.get("registrable_domain",""),json.dumps(result.get("top_reasons",[])),datetime.now(timezone.utc).isoformat(),source))
        return cur.lastrowid
class Credentials(BaseModel):
    email:str
    password:str
class ScanRequest(BaseModel): url:HttpUrl
class NoteRequest(BaseModel): scan_id:int; note:str
@app.get("/api/health")
def health(): return {"status":"online","engine":"FraudURL","database":"SQLite"}
@app.post("/api/auth/signup")
def signup(body:Credentials):
    email=body.email.strip().lower()
    if "@" not in email or len(body.password)<8: raise HTTPException(400,"Enter a valid email and password of at least 8 characters.")
    salt=secrets.token_hex(16)
    try:
        with db() as c:
            cur=c.execute("INSERT INTO users(email,salt,password_hash,created_at) VALUES(?,?,?,?)",(email,salt,pw_hash(body.password,salt),datetime.now(timezone.utc).isoformat()))
            uid=cur.lastrowid
            token=secrets.token_urlsafe(36); c.execute("INSERT INTO sessions VALUES(?,?,?)",(token,uid,datetime.now(timezone.utc).isoformat()))
        return {"token":token,"email":email}
    except sqlite3.IntegrityError: raise HTTPException(409,"An account with this email already exists.")
@app.post("/api/auth/login")
def login(body:Credentials):
    with db() as c: row=c.execute("SELECT * FROM users WHERE email=?",(body.email.strip().lower(),)).fetchone()
    if not row or not secrets.compare_digest(pw_hash(body.password,row["salt"]),row["password_hash"]): raise HTTPException(401,"Incorrect email or password.")
    token=secrets.token_urlsafe(36)
    with db() as c: c.execute("INSERT INTO sessions VALUES(?,?,?)",(token,row["id"],datetime.now(timezone.utc).isoformat()))
    return {"token":token,"email":row["email"]}
@app.get("/api/auth/me")
def me(authorization:str|None=Header(default=None)):
    uid=current_user(authorization)
    if not uid: raise HTTPException(401,"Please sign in.")
    with db() as c: row=c.execute("SELECT email FROM users WHERE id=?",(uid,)).fetchone()
    return {"email":row["email"]}
@app.post("/api/auth/logout")
def logout(authorization:str|None=Header(default=None)):
    if authorization and authorization.startswith("Bearer "):
        with db() as c: c.execute("DELETE FROM sessions WHERE token=?",(authorization[7:],))
    return {"ok":True}
@app.post("/api/scan")
def analyze(req:ScanRequest,authorization:str|None=Header(default=None)):
    uid=current_user(authorization)
    if not uid: raise HTTPException(401,"Please sign in to scan and save history.")
    url=str(req.url)
    try:
        raw=scan_url(url); sid=save_scan(uid,url,raw)
        return {"id":sid,"url":url,"verdict":raw.get("fraud_verdict","REVIEW"),"probability":raw.get("fraud_probability"),"domain":raw.get("registrable_domain",""),"reasons":raw.get("top_reasons",[])}
    except Exception as e: raise HTTPException(500,str(e))
@app.get("/api/history")
def history(authorization:str|None=Header(default=None)):
    uid=current_user(authorization)
    if not uid: raise HTTPException(401,"Please sign in.")
    with db() as c: rows=c.execute("SELECT * FROM scans WHERE user_id=? ORDER BY id DESC LIMIT 200",(uid,)).fetchall()
    return [dict(r) for r in rows]
@app.delete("/api/history")
def clear_history(authorization:str|None=Header(default=None)):
    uid=current_user(authorization)
    if not uid: raise HTTPException(401,"Please sign in.")
    with db() as c: c.execute("DELETE FROM scans WHERE user_id=?",(uid,))
    return {"message":"History cleared"}
@app.get("/api/analytics")
def analytics(authorization:str|None=Header(default=None)):
    uid=current_user(authorization)
    if not uid: raise HTTPException(401,"Please sign in.")
    with db() as c:
        total=c.execute("SELECT COUNT(*) n FROM scans WHERE user_id=?",(uid,)).fetchone()["n"]
        rows=c.execute("SELECT verdict,COUNT(*) n FROM scans WHERE user_id=? GROUP BY verdict",(uid,)).fetchall()
        recent=c.execute("SELECT substr(created_at,1,10) day,COUNT(*) n FROM scans WHERE user_id=? GROUP BY day ORDER BY day DESC LIMIT 7",(uid,)).fetchall()
    counts={r["verdict"]:r["n"] for r in rows}
    return {"total":total,"fraud":counts.get("FRAUD",0),"legitimate":counts.get("LEGITIMATE",0),"review":counts.get("REVIEW",0),"trend":list(reversed([dict(r) for r in recent]))}
@app.post("/api/bulk")
async def bulk(file:UploadFile=File(...),authorization:str|None=Header(default=None)):
    uid=current_user(authorization)
    if not uid: raise HTTPException(401,"Please sign in.")
    if not file.filename.lower().endswith((".csv",".txt")): raise HTTPException(400,"Upload a CSV or TXT file. Excel files should be saved as CSV first.")
    raw=(await file.read()).decode("utf-8-sig",errors="replace")
    sample=raw[:4096]
    try: dialect=csv.Sniffer().sniff(sample,delimiters=",;\\t|")
    except csv.Error: dialect=csv.excel
    reader=csv.DictReader(io.StringIO(raw),dialect=dialect)
    if not reader.fieldnames: raise HTTPException(400,"CSV must have a header row with a URL column.")
    col=next((h for h in reader.fieldnames if h and h.strip().lower() in ("url","link","website","web_url")),reader.fieldnames[0])
    results=[]
    for row in reader:
        url=(row.get(col) or "").strip()
        if not url: continue
        if not re.match(r"^https?://",url,re.I): url="https://"+url
        try:
            raw_result=scan_url(url); sid=save_scan(uid,url,raw_result,"CSV")
            results.append({"id":sid,"url":url,"verdict":raw_result.get("fraud_verdict","REVIEW"),"probability":raw_result.get("fraud_probability"),"domain":raw_result.get("registrable_domain",""),"reasons":raw_result.get("top_reasons",[])})
        except Exception as e: results.append({"url":url,"verdict":"ERROR","error":str(e)})
    return {"count":len(results),"results":results}
@app.post("/api/email-scan")
def email_scan(body:dict,authorization:str|None=Header(default=None)):
    uid=current_user(authorization)
    if not uid: raise HTTPException(401,"Please sign in.")
    urls=list(dict.fromkeys(re.findall(r"https?://[^\\s<>\\\"']+",str(body.get("text","")),re.I)))[:30]
    results=[]
    for url in urls:
        try:
            r=scan_url(url); sid=save_scan(uid,url,r,"EMAIL")
            results.append({"id":sid,"url":url,"verdict":r.get("fraud_verdict","REVIEW"),"probability":r.get("fraud_probability"),"domain":r.get("registrable_domain",""),"reasons":r.get("top_reasons",[])})
        except Exception as e: results.append({"url":url,"verdict":"ERROR","error":str(e)})
    return {"count":len(results),"results":results}
@app.post("/api/notes")
def add_note(body:NoteRequest,authorization:str|None=Header(default=None)):
    uid=current_user(authorization)
    if not uid: raise HTTPException(401,"Please sign in.")
    with db() as c:
        if not c.execute("SELECT id FROM scans WHERE id=? AND user_id=?",(body.scan_id,uid)).fetchone(): raise HTTPException(404,"Scan not found.")
        c.execute("INSERT INTO notes(scan_id,user_id,note,created_at) VALUES(?,?,?,?)",(body.scan_id,uid,body.note,datetime.now(timezone.utc).isoformat()))
    return {"ok":True}
