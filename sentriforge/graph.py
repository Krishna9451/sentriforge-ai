"""Opt-in LangGraph orchestration: supervisor, two independent LLM reviewers, judge."""
from typing_extensions import TypedDict
import time
import httpx
from .agent import Investigator
from .review import review, judge, groq_json

class State(TypedDict, total=False):
    request: object
    started: float
    report: dict
    specialists: dict
    graph_trace: list
    faithfulness: dict

ERRORS=(httpx.HTTPError, ValueError, KeyError, TypeError, IndexError, AttributeError)

def build_graph(store, supervisor_provider=None, reviewer_provider=groq_json):
    from langgraph.graph import StateGraph, START, END
    def supervisor(state):
        start=time.perf_counter()
        report=Investigator(store,supervisor_provider).investigate(state['request'],persist=False)
        return {'report':report,'specialists':{},'graph_trace':[{'node':'supervisor','status':report['status'],'duration_ms':round((time.perf_counter()-start)*1000,2)}]}
    def specialist(role):
        def run(state):
            start = time.perf_counter()
            status = 'ok'

            try:
                print(f"[{role}] Reviewer started", flush=True)

                result = review(
                    state['report'],
                    role,
                    reviewer_provider
                )

                print(f"[{role}] Reviewer successful", flush=True)

            except ERRORS as e:
                print(f"[{role}] ERROR: {type(e).__name__}: {e}", flush=True)

                result = {
                    'error': 'Reviewer unavailable or invalid output'
                }
                status = 'error'

            return {
                'specialists': {
                    **state['specialists'],
                    role: result
                },
                'graph_trace': state['graph_trace'] + [{
                    'node': role,
                    'status': status,
                    'duration_ms': round(
                        (time.perf_counter() - start) * 1000, 2
                    )
                }]
            }

        return run
    def evaluate(state):
        start=time.perf_counter(); status='ok'
        candidates={k:v for k,v in state['specialists'].items() if 'error' not in v}
        if state['report'].get('llm_commentary_unverified'):
            candidates['supervisor']=state['report']['llm_commentary_unverified']
        try:
            if not candidates: raise ValueError('No candidate')
            result=judge(state['report'],candidates,reviewer_provider)
        except ERRORS as e:
            print(f"[Judge] ERROR: {type(e).__name__}: {e}", flush=True)
            result={'verdict':'not_evaluated','reason':'No valid candidates or judge unavailable'}; status='error'
        return {'faithfulness':result,'graph_trace':state['graph_trace']+[{'node':'faithfulness_judge','status':status,'duration_ms':round((time.perf_counter()-start)*1000,2)}]}
    def finalize(state):
        r=state['report']
        if r['status']=='completed':
            r={**r,'orchestration':'langgraph','specialist_reviews_unverified':state['specialists'],'faithfulness_judge':state.get('faithfulness',{'verdict':'not_evaluated'}),'graph_trace':state['graph_trace'],'total_duration_ms':round((time.perf_counter()-state['started'])*1000,2)}
            store.save(r)
        return {'report':r}
    def route(state):
        r=state['report']
        return 'diagnostic' if r.get('mode')=='groq_tool_calling' else 'finalize'
    graph=StateGraph(State)
    for name,fn in [('supervisor',supervisor),('diagnostic',specialist('diagnostic')),('qa',specialist('qa')),('faithfulness_judge',evaluate),('finalize',finalize)]:
        graph.add_node(name,fn)
    graph.add_edge(START,'supervisor')
    graph.add_conditional_edges('supervisor',route,{'diagnostic':'diagnostic','finalize':'finalize'})
    graph.add_edge('diagnostic','qa'); graph.add_edge('qa','faithfulness_judge'); graph.add_edge('faithfulness_judge','finalize'); graph.add_edge('finalize',END)
    return graph.compile()

def investigate_graph(store, request, supervisor_provider=None, reviewer_provider=groq_json):
    start=time.perf_counter()
    return build_graph(store,supervisor_provider,reviewer_provider).invoke({'request':request,'started':start})['report']
