from fastapi import APIRouter
from fastapi.responses import PlainTextResponse
from app.models.schemas import StartTest, RecordEvent
from app.repositories.common import many
from app.services import testing
router=APIRouter(prefix='/testing',tags=['UX-тестирование'])
@router.get('/scenarios')
def scenarios():return many('testing','SELECT * FROM test_scenarios')
@router.post('/sessions',status_code=201)
def start(data:StartTest):return testing.start(data)
@router.post('/sessions/{session_id}/events')
def record(session_id:str,data:RecordEvent):return testing.record(session_id,data)
@router.post('/sessions/{session_id}/finish')
def finish(session_id:str):return testing.finish(session_id)
@router.get('/sessions/{session_id}/export',response_class=PlainTextResponse)
def export(session_id:str):return testing.export(session_id)
@router.get('/sessions/{session_id}/report',response_class=PlainTextResponse)
def report(session_id:str):
    return testing.report(session_id)
