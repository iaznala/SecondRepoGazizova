import sqlite3
from fastapi.testclient import TestClient
from app.main import app


def test_database_and_restart(tmp_path, monkeypatch):
    monkeypatch.setenv('MINTSTAY_DB_DIR', str(tmp_path))
    monkeypatch.setenv('MINTSTAY_SEED', '1')
    credentials={'email':'demo@example.com','password':'Test12345'}
    with TestClient(app) as c:
        assert c.get('/').status_code == 200
        assert c.get('/static/app.js').status_code == 200
        assert len(c.get('/catalog/hotels?city=Уфа').json()) == 3
        assert c.post('/users/register',json={**credentials,'name':'Тест'}).status_code == 201
        token=c.post('/users/login',json=credentials).json()['token']
        header={'X-Session-Token':token}
        payload={'room_id':'r11','check_in':'2027-01-10','check_out':'2027-01-12','guests':2,'guest_name':'Тест','phone':'89991234567','email':credentials['email'],'consent':True}
        response=c.post('/bookings/',json=payload,headers=header)
        assert response.status_code == 201, response.text
        bid=response.json()['id']
    with TestClient(app) as c:
        assert len(c.get('/catalog/hotels').json()) == 3
        token=c.post('/users/login',json=credentials).json()['token']
        rows=c.get('/bookings/',headers={'X-Session-Token':token}).json()
        assert rows[0]['id']==bid and rows[0]['total_price']==7800
    assert len(list(tmp_path.glob('*.sqlite3')))==5
    with sqlite3.connect(tmp_path/'identity.sqlite3') as con:
        assert con.execute('SELECT password_hash FROM users').fetchone()[0] != credentials['password']
