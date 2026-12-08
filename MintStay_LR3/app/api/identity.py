from fastapi import APIRouter, Header
from app.models.schemas import Register, Login
from app.services import identity
router=APIRouter(prefix='/users',tags=['Учётные записи'])
@router.post('/register',status_code=201)
def register(data:Register):return identity.register(data)
@router.post('/login')
def login(data:Login):return identity.login(data)
@router.get('/me')
def me(x_session_token:str|None=Header(default=None)):
    return identity.authenticated(x_session_token)

from app.models.schemas import UserChange
@router.get('/admin/list')
def list_users(x_session_token:str|None=Header(default=None)):
    identity.require(x_session_token,'admin')
    return identity.list_users()
@router.patch('/admin/{user_id}')
def change_user(user_id:str,data:UserChange,x_session_token:str|None=Header(default=None)):
    return identity.change_user(user_id,data,identity.require(x_session_token,'admin'))
@router.post('/logout')
def logout(x_session_token:str|None=Header(default=None)):
    identity.authenticated(x_session_token)
    identity.execute('identity','DELETE FROM sessions WHERE token=?',(x_session_token,))
    return {'message':'Logged out'}

def seed_admin():
    identity.seed_admin()
