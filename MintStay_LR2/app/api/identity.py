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
