import json
from fastapi import HTTPException
from app.repositories.common import uid, now, one, many, execute

DEFAULT_SCENARIOS=[('search','Поиск гостиницы',13.64),('select','Выбор гостиницы и номера',8.80),('login','Авторизация',11.00),('booking','Оформление бронирования',15.20)]

def seed_scenarios():
    for sid,name,seconds in DEFAULT_SCENARIOS:
        execute('testing','INSERT OR IGNORE INTO test_scenarios VALUES (?,?,?)',(sid,name,seconds))

def start(data):
    if not one('testing','SELECT id FROM test_scenarios WHERE id=?',(data.scenario_id,)):
        raise HTTPException(404,'Scenario not found')
    sid=uid()
    execute('testing','INSERT INTO test_sessions VALUES (?,?,?,?,?)',(sid,data.tester_code,data.scenario_id,now(),None))
    return {'id':sid,'scenario_id':data.scenario_id}

def record(session_id,data):
    session=one('testing','SELECT * FROM test_sessions WHERE id=?',(session_id,))
    if not session:raise HTTPException(404,'Test session not found')
    if session['finished_at']:raise HTTPException(409,'Session already finished')
    execute('testing','INSERT INTO test_events VALUES (?,?,?,?,?)',(uid(),session_id,now(),data.action,data.outcome))
    return {'message':'Event recorded'}

def finish(session_id):
    if not one('testing','SELECT id FROM test_sessions WHERE id=?',(session_id,)):
        raise HTTPException(404,'Test session not found')
    execute('testing','UPDATE test_sessions SET finished_at=COALESCE(finished_at,?) WHERE id=?',(now(),session_id))
    return {'message':'Session finished'}

def export(session_id):
    if not one('testing','SELECT id FROM test_sessions WHERE id=?',(session_id,)):
        raise HTTPException(404,'Test session not found')
    events=many('testing','SELECT time,action,outcome FROM test_events WHERE session_id=? ORDER BY time',(session_id,))
    return '\n'.join(json.dumps({'session_id':session_id,**event},ensure_ascii=False) for event in events) + ('\n' if events else '')

def report(session_id):
    import csv, io
    from datetime import datetime
    session=one('testing','SELECT s.*, t.benchmark_seconds FROM test_sessions s JOIN test_scenarios t ON t.id=s.scenario_id WHERE s.id=?',(session_id,))
    if not session: raise HTTPException(404,'Test session not found')
    duration=(datetime.fromisoformat(session['finished_at'])-datetime.fromisoformat(session['started_at'])).total_seconds() if session['finished_at'] else ''
    output=io.StringIO(); w=csv.writer(output); w.writerow(['session_id','scenario_id','duration_seconds','benchmark_seconds']); w.writerow([session_id,session['scenario_id'],duration,session['benchmark_seconds']]); return output.getvalue()
