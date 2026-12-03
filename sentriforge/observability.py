"""Local telemetry plus explicitly opt-in metadata-only LangSmith export."""
import os, uuid
from datetime import datetime, timedelta, timezone

def export_trace(report):
    if os.getenv('SENTRIFORGE_LANGSMITH','false').lower()!='true': return 'disabled'
    if not os.getenv('LANGSMITH_API_KEY'): return 'missing_key'
    try:
        from langsmith import Client
        client=Client()
        end=datetime.now(timezone.utc)
        duration=report.get('total_duration_ms',report.get('duration_ms',0))
        # No prompts, sources, IDs, readings, secrets, or model prose are exported.
        client.create_run('SentriForge investigation',inputs={'mode':report.get('mode'),'orchestration':report.get('orchestration','direct')},run_type='chain',id=uuid.uuid4(),project_name=os.getenv('LANGSMITH_PROJECT','sentriforge-ai'),start_time=end-timedelta(milliseconds=duration),end_time=end,outputs={'duration_ms':duration,'tool_trace':report.get('trace',[]),'graph_trace':report.get('graph_trace',[])})
        client.flush()
        return 'submitted'
    except Exception:
        # Optional telemetry must not prevent a local investigation.
        return 'export_failed'
