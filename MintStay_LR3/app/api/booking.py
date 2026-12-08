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

from app.models.schemas import BookingChange
from app.repositories.common import many, one
from fastapi import HTTPException
from datetime import date
@router.post('/{booking_id}/cancel')
def cancel(booking_id:str,x_session_token:str|None=Header(default=None)):
    u=identity.authenticated(x_session_token); b=booking.get_own(booking_id,u['id'])
    if b['status']!='pending' or b['check_in']<=date.today().isoformat(): raise HTTPException(409,'Only unpaid future bookings can be cancelled; use refund for paid bookings')
    return booking.set_status(booking_id,'cancelled')
@router.get('/staff/hotel/{hotel_id}')
def staff_list(hotel_id:str,x_session_token:str|None=Header(default=None)):
    identity.hotel_access(x_session_token,hotel_id); return many('booking','SELECT * FROM bookings WHERE hotel_id=?',(hotel_id,))
@router.patch('/staff/{booking_id}')
def staff_change(booking_id:str,data:BookingChange,x_session_token:str|None=Header(default=None)):
    b=one('booking','SELECT * FROM bookings WHERE id=?',(booking_id,))
    if not b: raise HTTPException(404,'Booking not found')
    identity.hotel_access(x_session_token,b['hotel_id'])
    if not ((b['status']=='pending' and data.status=='cancelled') or (b['status']=='confirmed' and data.status=='completed' and b['check_out']<=date.today().isoformat())): raise HTTPException(409,'Invalid status transition')
    return booking.set_status(booking_id,data.status)
