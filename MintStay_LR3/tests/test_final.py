from fastapi.testclient import TestClient
from app.main import app
from datetime import date,timedelta

def test_final_workflow(tmp_path,monkeypatch):
    monkeypatch.setenv('MINTSTAY_DB_DIR',str(tmp_path)); monkeypatch.setenv('MINTSTAY_SEED','1')
    monkeypatch.setenv('MINTSTAY_ADMIN_EMAIL','admin@example.com'); monkeypatch.setenv('MINTSTAY_ADMIN_PASSWORD','AdminTest123')
    with TestClient(app) as c:
        assert 'Рабочий кабинет' in c.get('/workspace').text
        assert '/static/app.js' in c.get('/').text
        p={'email':'staff@example.com','password':'TestPassword123'}
        uid=c.post('/users/register',json={**p,'name':'Сотрудник'}).json()['id']
        def login(p):return {'X-Session-Token':c.post('/users/login',json=p).json()['token']}
        h=login(p); a=login({'email':'admin@example.com','password':'AdminTest123'})
        assert c.get('/users/admin/list',headers=h).status_code==403
        assert c.patch('/users/admin/'+uid,headers=a,json={'role':'staff','status':'active','hotel_id':'h1'}).status_code==200
        assert c.get('/bookings/staff/hotel/h1',headers=h).status_code==200
        assert c.get('/bookings/staff/hotel/h2',headers=h).status_code==403
        assert c.put('/catalog/rooms/r11',headers=h,json={'name':'Стандарт','capacity':2,'price_per_night':4000,'status':'active'}).status_code==200
        start=(date.today()+timedelta(days=10)).isoformat(); end=(date.today()+timedelta(days=12)).isoformat()
        q={'check_in':start,'check_out':end,'guests':1}
        url='/catalog/rooms/r11/availability'
        assert c.get(url,params=q).json()['available']
        b=c.post('/bookings/',headers=h,json={**q,'room_id':'r11','guest_name':'Тест','phone':'89991234567','email':p['email'],'consent':True})
        assert b.status_code==201,b.text
        assert not c.get(url,params=q).json()['available']
        assert c.post('/bookings/'+b.json()['id']+'/cancel',headers=h).status_code==200
        assert c.get(url,params=q).json()['available']
        sid=c.post('/testing/sessions',json={'tester_code':'T01','scenario_id':'search'}).json()['id']
        assert c.post(f'/testing/sessions/{sid}/finish').status_code==200
        assert 'duration_seconds' in c.get(f'/testing/sessions/{sid}/report').text
        assert c.post('/users/logout',headers=h).status_code==200
        assert c.get('/users/me',headers=h).status_code==401
