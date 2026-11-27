#!/usr/bin/env python3
# ModeusChat Online API - Python 3, standard library only.
# Run locally: python server.py
# For public access, deploy this folder to a Python hosting service with persistent storage.
import json
import os
import re
import secrets
import sqlite3
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

DB_PATH = os.environ.get("MODEUS_DB", "modeuschat.db")
HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8080"))

def db():
    con = sqlite3.connect(DB_PATH, timeout=20)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("""CREATE TABLE IF NOT EXISTS users(
        username TEXT PRIMARY KEY, salt BLOB NOT NULL, password_hash BLOB NOT NULL)""")
    con.execute("""CREATE TABLE IF NOT EXISTS sessions(
        token TEXT PRIMARY KEY, username TEXT NOT NULL)""")
    con.execute("""CREATE TABLE IF NOT EXISTS messages(
        id INTEGER PRIMARY KEY AUTOINCREMENT, sender TEXT NOT NULL,
        recipient TEXT NOT NULL, body TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
    con.commit()
    return con

def password_hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120000)

class Handler(BaseHTTPRequestHandler):
    server_version = "ModeusChatAPI/1.0"

    def send_text(self, code, text):
        raw = text.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def read_form(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length > 8192:
            raise ValueError("request_too_large")
        raw = self.rfile.read(length).decode("utf-8")
        return {k: v[0] for k, v in parse_qs(raw, keep_blank_values=True).items()}

    def auth(self, con, form):
        row = con.execute(
            "SELECT username FROM sessions WHERE token=?",
            (form.get("token", ""),)).fetchone()
        return row[0] if row else None

    def do_GET(self):
        parsed = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(parsed.query).items()}
        con = db()
        try:
            if parsed.path == "/health":
                return self.send_text(200, "MODEUS_OK")
            if parsed.path == "/users":
                row = con.execute("SELECT username FROM sessions").fetchall()
                return self.send_text(200, "\n".join(sorted(set(x[0] for x in row))))
            if parsed.path == "/inbox":
                username = q.get("username", "")
                token = q.get("token", "")
                session = con.execute("SELECT username FROM sessions WHERE token=?", (token,)).fetchone()
                if not session or session[0] != username:
                    return self.send_text(401, "AUTH_ERROR")
                after = max(0, int(q.get("after", "0")))
                rows = con.execute(
                    "SELECT id,sender,body FROM messages WHERE recipient=? AND id>? ORDER BY id LIMIT 50",
                    (username, after)).fetchall()
                # Tab-separated, URL-safe Base64 fields; one message per line.
                import base64
                out = []
                for mid, sender, body in rows:
                    enc_sender = base64.urlsafe_b64encode(sender.encode()).decode()
                    enc_body = base64.urlsafe_b64encode(body.encode()).decode()
                    out.append("%d\t%s\t%s" % (mid, enc_sender, enc_body))
                return self.send_text(200, "\n".join(out))
            return self.send_text(404, "NOT_FOUND")
        except Exception:
            return self.send_text(400, "BAD_REQUEST")
        finally:
            con.close()

    def do_POST(self):
        try:
            form = self.read_form()
        except Exception:
            return self.send_text(400, "BAD_REQUEST")
        con = db()
        try:
            path = urlparse(self.path).path
            if path == "/register":
                username, password = form.get("username", "").strip(), form.get("password", "")
                if not re.fullmatch(r"[A-Za-z0-9_]{3,20}", username):
                    return self.send_text(400, "BAD_USERNAME")
                if len(password) < 8 or len(password) > 128:
                    return self.send_text(400, "BAD_PASSWORD")
                salt = secrets.token_bytes(16)
                try:
                    con.execute("INSERT INTO users VALUES(?,?,?)",
                                (username, salt, password_hash(password, salt)))
                    con.commit()
                except sqlite3.IntegrityError:
                    return self.send_text(409, "USER_EXISTS")
                return self.send_text(200, "REGISTER_OK")
            if path == "/login":
                username, password = form.get("username", "").strip(), form.get("password", "")
                row = con.execute("SELECT salt,password_hash FROM users WHERE username=?",
                                  (username,)).fetchone()
                if not row or not secrets.compare_digest(password_hash(password, row[0]), row[1]):
                    return self.send_text(401, "LOGIN_ERROR")
                token = secrets.token_urlsafe(32)
                con.execute("INSERT INTO sessions VALUES(?,?)", (token, username))
                con.commit()
                return self.send_text(200, token)
            if path == "/send":
                sender = self.auth(con, form)
                if not sender:
                    return self.send_text(401, "AUTH_ERROR")
                recipient = form.get("to", "").strip()
                body = form.get("message", "")
                if not recipient or len(body) < 1 or len(body) > 1000:
                    return self.send_text(400, "BAD_MESSAGE")
                exists = con.execute("SELECT 1 FROM users WHERE username=?", (recipient,)).fetchone()
                if not exists:
                    return self.send_text(404, "NO_SUCH_USER")
                con.execute("INSERT INTO messages(sender,recipient,body) VALUES(?,?,?)",
                            (sender, recipient, body))
                con.commit()
                return self.send_text(200, "SEND_OK")
            return self.send_text(404, "NOT_FOUND")
        except Exception:
            return self.send_text(400, "BAD_REQUEST")
        finally:
            con.close()

    def log_message(self, fmt, *args):
        # Avoid logging passwords or message contents.
        print("%s - %s" % (self.address_string(), fmt % args))

if __name__ == "__main__":
    db().close()
    print("ModeusChat API listening on %s:%s" % (HOST, PORT))
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
