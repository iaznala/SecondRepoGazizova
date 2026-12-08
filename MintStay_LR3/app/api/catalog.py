from datetime import date
from fastapi import APIRouter, Header, HTTPException
from app.models.schemas import HotelIn, RoomIn, RoomChange
from app.services import catalog, identity
from app.repositories.common import one, execute
router=APIRouter(prefix='/catalog',tags=['Каталог'])
@router.post('/hotels',status_code=201)
def add_hotel(data:HotelIn,x_session_token:str|None=Header(default=None)):
    identity.require(x_session_token,'admin'); return catalog.create_hotel(data)
@router.get('/hotels')
def get_hotels(city:str|None=None,check_in:date|None=None,check_out:date|None=None,guests:int=1):
    rows=catalog.hotels(city)
    if check_in or check_out:
        if not check_in or not check_out or check_out<=check_in or guests<1: raise HTTPException(422,'Invalid search parameters')
        rows=[h for h in rows if any(catalog.available(r['id'],check_in,check_out,guests) for r in catalog.rooms(h['id']))]
    return rows
@router.get('/hotels/{hotel_id}')
def hotel(hotel_id:str):
    h=one('catalog','SELECT * FROM hotels WHERE id=?',(hotel_id,))
    if not h: raise HTTPException(404,'Hotel not found')
    return h
@router.put('/hotels/{hotel_id}')
def edit_hotel(hotel_id:str,data:HotelIn,x_session_token:str|None=Header(default=None)):
    identity.hotel_access(x_session_token,hotel_id); hotel(hotel_id)
    execute('catalog','UPDATE hotels SET name=?,city=?,address=?,description=?,rating=? WHERE id=?',(data.name,data.city,data.address,data.description,data.rating,hotel_id)); return hotel(hotel_id)
@router.post('/rooms',status_code=201)
def add_room(data:RoomIn,x_session_token:str|None=Header(default=None)):
    identity.hotel_access(x_session_token,data.hotel_id); return catalog.create_room(data)
@router.get('/hotels/{hotel_id}/rooms')
def get_rooms(hotel_id:str):
    hotel(hotel_id); return catalog.rooms(hotel_id)
@router.get('/rooms/{room_id}/availability')
def availability(room_id:str,check_in:date,check_out:date,guests:int=1):
    return {'available':catalog.available(room_id,check_in,check_out,guests)}
@router.put('/rooms/{room_id}')
def edit_room(room_id:str,data:RoomChange,x_session_token:str|None=Header(default=None)):
    r=one('catalog','SELECT * FROM rooms WHERE id=?',(room_id,))
    if not r: raise HTTPException(404,'Room not found')
    identity.hotel_access(x_session_token,r['hotel_id'])
    execute('catalog','UPDATE rooms SET name=?,capacity=?,price_per_night=?,status=? WHERE id=?',(data.name,data.capacity,data.price_per_night,data.status,room_id)); return one('catalog','SELECT * FROM rooms WHERE id=?',(room_id,))
