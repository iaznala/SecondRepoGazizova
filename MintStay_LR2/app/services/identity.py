import hashlib
import hmac
import secrets
import sqlite3
from fastapi import HTTPException
from app.repositories.common import uid, now, one, execute

def password_hash(password):
    salt = secrets.token_bytes(16)
    key = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 200_000)
    return f'{salt.hex()}:{key.hex()}'

def verify_password(password, encoded):
    try:
        salt, expected = encoded.split(':', 1)
        result = hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 200_000)
        return hmac.compare_digest(result, bytes.fromhex(expected))
    except (ValueError, TypeError):
        return False

def register(data):
    user_id = uid()
    try:
        execute('identity', 'INSERT INTO users (id,name,email,password_hash,role,status,created_at) VALUES (?,?,?,?,?,?,?)', (user_id,data.name,data.email.lower(),password_hash(data.password),'client','active',now()))
    except sqlite3.IntegrityError:
        raise HTTPException(409, 'Email already registered')
    return {'id': user_id, 'email': data.email.lower(), 'role': 'client'}

def login(data):
    user = one('identity', 'SELECT * FROM users WHERE email=?', (data.email.lower(),))
    if not user or not verify_password(data.password, user['password_hash']) or user['status']!='active':
        raise HTTPException(401, 'Invalid credentials')
    token = secrets.token_urlsafe(24)
    execute('identity', 'INSERT INTO sessions VALUES (?,?,?)', (token,user['id'],now()))
    return {'token':token, 'user_id':user['id']}

def authenticated(token):
    if not token:
        raise HTTPException(401, 'X-Session-Token required')
    user = one('identity', '''SELECT u.id,u.email,u.name,u.role,u.status FROM users u JOIN sessions s ON s.user_id=u.id WHERE s.token=?''', (token,))
    if not user or user['status']!='active':
        raise HTTPException(401, 'Invalid session')
    return user
