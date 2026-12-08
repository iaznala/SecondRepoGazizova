from fastapi import APIRouter
from app.models.schemas import HotelIn, RoomIn
from app.services import catalog
router=APIRouter(prefix='/catalog',tags=['Каталог'])
@router.post('/hotels',status_code=201)
def add_hotel(data:HotelIn):return catalog.create_hotel(data)
@router.get('/hotels')
def get_hotels(city:str|None=None):return catalog.hotels(city)
@router.post('/rooms',status_code=201)
def add_room(data:RoomIn):return catalog.create_room(data)
@router.get('/hotels/{hotel_id}/rooms')
def get_rooms(hotel_id:str):return catalog.rooms(hotel_id)
