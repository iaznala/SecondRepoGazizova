from fastapi import APIRouter, Header
from app.services import identity,payment
router=APIRouter(prefix='/payments',tags=['Платежи (демонстрация)'])
@router.post('/{booking_id}/pay')
def pay(booking_id:str,x_session_token:str|None=Header(default=None)):
    return payment.pay(booking_id,identity.authenticated(x_session_token)['id'])
@router.post('/{booking_id}/refund')
def refund(booking_id:str,x_session_token:str|None=Header(default=None)):
    return payment.refund(booking_id,identity.authenticated(x_session_token)['id'])
