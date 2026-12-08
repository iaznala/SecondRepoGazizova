"""Mock payment service: stores statuses; never charges real money."""
from fastapi import HTTPException
from app.repositories.common import uid, now, one, execute
from app.services.booking import get_own, set_status

def pay(booking_id,user_id):
    booking=get_own(booking_id,user_id)
    if booking['status']!='pending':
        raise HTTPException(409,'Booking is not awaiting payment')
    if one('payment','SELECT id FROM payments WHERE booking_id=?',(booking_id,)):
        raise HTTPException(409,'Payment already exists')
    pid=uid();ts=now()
    execute('payment','INSERT INTO payments VALUES (?,?,?,?,?,?)',(pid,booking_id,booking['total_price'],'paid','DEMO-'+pid[:8],ts))
    execute('payment','INSERT INTO payment_attempts VALUES (?,?,?,?)',(uid(),pid,'success',ts))
    set_status(booking_id,'confirmed')
    return one('payment','SELECT * FROM payments WHERE id=?',(pid,))

def refund(booking_id,user_id):
    booking=get_own(booking_id,user_id)
    payment=one('payment','SELECT * FROM payments WHERE booking_id=?',(booking_id,))
    if booking['status']!='confirmed' or not payment:
        raise HTTPException(409,'No confirmed paid booking')
    rid=uid()
    execute('payment','INSERT INTO refunds VALUES (?,?,?,?,?)',(rid,payment['id'],payment['amount'],'refunded',now()))
    execute('payment','UPDATE payments SET status=? WHERE id=?',('refunded',payment['id']))
    set_status(booking_id,'cancelled')
    return one('payment','SELECT * FROM refunds WHERE id=?',(rid,))
