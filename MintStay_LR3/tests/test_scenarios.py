"""API functional tests using independent temporary databases, no user data."""
import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv('MINTSTAY_DB_DIR',str(tmp_path))
    monkeypatch.setenv('MINTSTAY_SEED','0')
    monkeypatch.setenv('MINTSTAY_ADMIN_EMAIL','admin@example.com')
    monkeypatch.setenv('MINTSTAY_ADMIN_PASSWORD','AdminTest123')
    with TestClient(app) as c:
        yield c

def setup_customer_and_room(c):
    register=c.post('/users/register',json={'name':'Тест','email':'study@example.com','password':'StrongPassword123'})
    assert register.status_code==201, register.text
    token=c.post('/users/login',json={'email':'study@example.com','password':'StrongPassword123'}).json()['token']
    admin={'X-Session-Token':c.post('/users/login',json={'email':'admin@example.com','password':'AdminTest123'}).json()['token']}
    hotel=c.post('/catalog/hotels',headers=admin,json={'name':'Учебная гостиница','city':'Уфа','address':'Тестовая, 1'}).json()
    room=c.post('/catalog/rooms',headers=admin,json={'hotel_id':hotel['id'],'name':'Стандарт','capacity':2,'price_per_night':3000}).json()
    return {'X-Session-Token':token},hotel,room

def test_five_contexts_and_health(client):
    r=client.get('/health');assert r.status_code==200
    assert r.json()['contexts']==5
    paths=client.get('/openapi.json').json()['paths']
    assert '/catalog/hotels' in paths and '/bookings/' in paths and '/payments/{booking_id}/pay' in paths

def test_register_and_duplicate(client):
    payload={'name':'Тест','email':'study@example.com','password':'StrongPassword123'}
    assert client.post('/users/register',json=payload).status_code==201
    assert client.post('/users/register',json=payload).status_code==409
    assert client.post('/users/login',json={'email':payload['email'],'password':'wrong'}).status_code==401

def test_catalog_search(client):
    _,hotel,room=setup_customer_and_room(client)
    found=client.get('/catalog/hotels?city=Уфа').json()
    assert len(found)==1 and found[0]['id']==hotel['id']
    assert client.get(f"/catalog/hotels/{hotel['id']}/rooms").json()[0]['id']==room['id']

def test_booking_payment_refund(client):
    header,hotel,room=setup_customer_and_room(client)
    payload={'room_id':room['id'],'check_in':'2027-01-10','check_out':'2027-01-12','guests':2,'guest_name':'Учебный клиент','phone':'89991234567','email':'study@example.com','consent':True}
    response=client.post('/bookings/',headers=header,json=payload)
    assert response.status_code==201, response.text
    booking=response.json();assert booking['total_price']==6000 and booking['status']=='pending'
    assert client.post('/bookings/',headers=header,json=payload).status_code==409
    assert client.post('/bookings/',json=payload).status_code==401
    paid=client.post(f"/payments/{booking['id']}/pay",headers=header)
    assert paid.status_code==200 and paid.json()['status']=='paid'
    assert client.get(f"/bookings/{booking['id']}",headers=header).json()['status']=='confirmed'
    refunded=client.post(f"/payments/{booking['id']}/refund",headers=header)
    assert refunded.status_code==200 and refunded.json()['status']=='refunded'
    assert client.get(f"/bookings/{booking['id']}",headers=header).json()['status']=='cancelled'

def test_invalid_booking_dates(client):
    header,_,room=setup_customer_and_room(client)
    p={'room_id':room['id'],'check_in':'2027-03-10','check_out':'2027-03-09','guests':1,'guest_name':'Тест','phone':'89991234567','email':'study@example.com','consent':True}
    assert client.post('/bookings/',json=p,headers=header).status_code==422

def test_ux_scenarios_and_jsonl(client):
    scenarios=client.get('/testing/scenarios').json()
    assert len(scenarios)==4 and scenarios[0]['benchmark_seconds']>0
    session=client.post('/testing/sessions',json={'tester_code':'T01','scenario_id':'search'}).json()
    sid=session['id']
    assert client.post(f'/testing/sessions/{sid}/events',json={'action':'Нажатие Найти','outcome':'success'}).status_code==200
    assert client.post(f'/testing/sessions/{sid}/finish').status_code==200
    exported=client.get(f'/testing/sessions/{sid}/export').text
    assert 'Нажатие Найти' in exported and 'T01' not in exported
