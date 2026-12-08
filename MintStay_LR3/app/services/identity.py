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


def seed_admin():
    import os
    email=os.getenv('MINTSTAY_ADMIN_EMAIL'); password=os.getenv('MINTSTAY_ADMIN_PASSWORD')
    if email and password and len(password)>=8:
        execute('identity','INSERT OR IGNORE INTO users VALUES (?,?,?,?,?,?,?)',(uid(),'Администратор',email.lower(),password_hash(password),'admin','active',now()))

def require(token,*roles):
    user=authenticated(token)
    if user['role'] not in roles: raise HTTPException(403,'Insufficient permissions')
    return user

def list_users():
    from app.repositories.common import many
    return many('identity','SELECT u.id,u.name,u.email,u.role,u.status,s.hotel_id FROM users u LEFT JOIN hotel_staff s ON s.user_id=u.id')

def change_user(user_id,data,actor):
    from app.db import connect
    if user_id==actor['id']: raise HTTPException(409,'Cannot change own account')
    if data.role=='staff' and not one('catalog','SELECT id FROM hotels WHERE id=?',(data.hotel_id,)):
        raise HTTPException(422,'Staff hotel required')
    with connect('identity') as c:
        if not c.execute('UPDATE users SET role=?,status=? WHERE id=?',(data.role,data.status,user_id)).rowcount: raise HTTPException(404,'User not found')
        c.execute('DELETE FROM hotel_staff WHERE user_id=?',(user_id,))
        if data.role=='staff': c.execute('INSERT INTO hotel_staff VALUES (?,?)',(user_id,data.hotel_id))
        c.execute('INSERT INTO admin_audit VALUES (?,?,?,?,?)',(uid(),actor['id'],user_id,f'{data.role}:{data.status}',now()))
    return {'id':user_id,'role':data.role,'status':data.status,'hotel_id':data.hotel_id}

def hotel_access(token,hotel_id):
    user=require(token,'admin','staff')
    if user['role']=='staff' and not one('identity','SELECT user_id FROM hotel_staff WHERE user_id=? AND hotel_id=?',(user['id'],hotel_id)):
        raise HTTPException(403,'Hotel access denied')
    return user
