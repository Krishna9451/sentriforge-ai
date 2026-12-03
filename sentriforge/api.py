import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from .config import ROOT
from .schemas import InvestigateRequest, Approval
from .simulator import sample, SCENARIOS
from .store import Store
from .agent import Investigator
from .ml import evaluate
from .evals import run_evals

app=FastAPI(title='SentriForge AI',version='1.1.0',description='Local software-only agentic QA demonstration. No industrial controls.')
app.mount('/static',StaticFiles(directory=ROOT/'static'),name='static')

def store(): return Store()
@app.get('/')
def home(): return FileResponse(ROOT/'static'/'index.html')
@app.get('/api/health')
def health(): return {'status':'ok','llm_configured':bool(os.getenv('GROQ_API_KEY')),'retrieval_backend':os.getenv('RETRIEVAL_BACKEND','tfidf'),'orchestration':os.getenv('SENTRIFORGE_ORCHESTRATION','direct'),'scope':'simulation only'}
@app.get('/api/scenarios')
def scenarios(): return {s:sample(s).model_dump() for s in SCENARIOS}
@app.post('/api/investigate')
def investigate(request:InvestigateRequest):
    from .observability import export_trace
    if os.getenv('SENTRIFORGE_ORCHESTRATION','direct')=='langgraph':
        from .graph import investigate_graph
        try: report=investigate_graph(store(),request)
        except ImportError: raise HTTPException(503,'Install requirements-advanced.txt or set SENTRIFORGE_ORCHESTRATION=direct')
    else: report=Investigator(store()).investigate(request)
    if report['status']=='completed':
        report={**report,'telemetry_export':export_trace(report)}
    return report
@app.get('/api/incidents')
def incidents(): return store().history(30)
@app.get('/api/incidents/{id}')
def incident(id:str):
    r=store().get(id)
    if not r: raise HTTPException(404,'Incident not found')
    return r
@app.post('/api/incidents/{id}/approval')
def approval(id:str,decision:Approval):
    try: return store().decide(id,decision.approved)
    except KeyError: raise HTTPException(404,'Incident not found')
    except ValueError: raise HTTPException(409,'Decision already recorded')
@app.get('/api/metrics')
def metrics(): return evaluate()
@app.get('/api/evals')
def evals(): return run_evals()
