from datetime import date
from fastapi import HTTPException
from app.repositories.common import uid, now, one, many, execute

def create(data, user_id):
    room=one('catalog','SELECT * FROM rooms WHERE id=?',(data.room_id,))
    if room is None or room['status']!='active':
        raise HTTPException(404,'Room not found')
    if data.check_out <= data.check_in:
        raise HTTPException(422,'Check-out must be later than check-in')
    if not data.consent:
        raise HTTPException(422,'Consent required')
    if data.guests > room['capacity']:
        raise HTTPException(422,'Too many guests')
    from app.db import connect
    from app.services.catalog import available
    bid=uid();ts=now(); nights=(data.check_out-data.check_in).days
    with connect('booking') as c:
        c.execute('BEGIN IMMEDIATE')
        if not available(data.room_id,data.check_in,data.check_out,data.guests):
            raise HTTPException(409,'Room unavailable for selected dates')
        c.execute('INSERT INTO bookings VALUES (?,?,?,?,?,?,?,?,?,?)',(bid,user_id,room['hotel_id'],room['id'],data.check_in.isoformat(),data.check_out.isoformat(),data.guests,nights*room['price_per_night'],'pending',ts))
        c.execute('INSERT INTO booking_guests VALUES (?,?,?,?,?)',(bid,data.guest_name,data.phone,data.email,ts))
        c.execute('INSERT INTO status_history VALUES (?,?,?,?,?)',(uid(),bid,None,'pending',ts))
    return one('booking','SELECT * FROM bookings WHERE id=?',(bid,))

def user_bookings(user_id):
    return many('booking','SELECT * FROM bookings WHERE user_id=? ORDER BY created_at DESC',(user_id,))

def get_own(booking_id,user_id):
    item=one('booking','SELECT * FROM bookings WHERE id=? AND user_id=?',(booking_id,user_id))
    if not item:raise HTTPException(404,'Booking not found')
    return item

def set_status(booking_id,status):
    current=one('booking','SELECT * FROM bookings WHERE id=?',(booking_id,))
    if not current:raise HTTPException(404,'Booking not found')
    execute('booking','UPDATE bookings SET status=? WHERE id=?',(status,booking_id))
    execute('booking','INSERT INTO status_history VALUES (?,?,?,?,?)',(uid(),booking_id,current['status'],status,now()))
    return one('booking','SELECT * FROM bookings WHERE id=?',(booking_id,))
