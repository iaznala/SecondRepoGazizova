from fastapi import APIRouter, Header
from app.models.schemas import BookingIn
from app.services import identity,booking
router=APIRouter(prefix='/bookings',tags=['Бронирования'])
@router.post('/',status_code=201)
def create(data:BookingIn,x_session_token:str|None=Header(default=None)):
    user=identity.authenticated(x_session_token)
    return booking.create(data,user['id'])
@router.get('/')
def list_own(x_session_token:str|None=Header(default=None)):
    user=identity.authenticated(x_session_token)
    return booking.user_bookings(user['id'])
@router.get('/{booking_id}')
def get(booking_id:str,x_session_token:str|None=Header(default=None)):
    user=identity.authenticated(x_session_token)
    return booking.get_own(booking_id,user['id'])
