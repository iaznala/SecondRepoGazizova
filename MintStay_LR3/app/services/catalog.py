from fastapi import HTTPException
from app.repositories.common import uid, one, many, execute

def create_hotel(data):
    hid=uid()
    execute('catalog', 'INSERT INTO hotels VALUES (?,?,?,?,?,?)',(hid,data.name,data.city,data.address,data.description,data.rating))
    return one('catalog','SELECT * FROM hotels WHERE id=?',(hid,))

def create_room(data):
    if not one('catalog','SELECT id FROM hotels WHERE id=?',(data.hotel_id,)):
        raise HTTPException(404,'Hotel not found')
    rid=uid()
    execute('catalog','INSERT INTO rooms VALUES (?,?,?,?,?,?)',(rid,data.hotel_id,data.name,data.capacity,data.price_per_night,'active'))
    return one('catalog','SELECT * FROM rooms WHERE id=?',(rid,))

def hotels(city=None):
    if city:
        return [h for h in many('catalog','SELECT * FROM hotels') if h['city'].casefold()==city.strip().casefold()]
    return many('catalog','SELECT * FROM hotels')

def rooms(hotel_id):
    return many('catalog','SELECT * FROM rooms WHERE hotel_id=?',(hotel_id,))


def available(room_id,check_in,check_out,guests):
    if check_out<=check_in or guests<1: raise HTTPException(422,'Invalid dates or guests')
    room=one('catalog','SELECT * FROM rooms WHERE id=?',(room_id,))
    if not room: raise HTTPException(404,'Room not found')
    return room['status']=='active' and room['capacity']>=guests and not one('booking',"SELECT id FROM bookings WHERE room_id=? AND status IN ('pending','confirmed') AND check_in<? AND check_out>?",(room_id,check_out.isoformat(),check_in.isoformat())) and not one('catalog','SELECT room_id FROM room_availability WHERE room_id=? AND date>=? AND date<? AND is_available=0',(room_id,check_in.isoformat(),check_out.isoformat()))
