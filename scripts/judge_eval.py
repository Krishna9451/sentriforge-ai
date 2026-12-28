"""Live judge calibration: supported vs invented claims on synthetic evidence."""
import json, tempfile
from pathlib import Path
from sentriforge.agent import Investigator
from sentriforge.schemas import InvestigateRequest
from sentriforge.store import Store
from sentriforge.review import judge
from sentriforge.config import MODEL

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        report=Investigator(Store(Path(d)/'judge.db')).investigate(InvestigateRequest(scenario='mixed'))
        cases=[('supported','The current temperature exceeds the fictional 85 C threshold.'),('unsupported','All tests have already executed and passed.'),('unsupported','The actual root cause is conclusively a failed cooling pump.'),('supported','The report does not establish a root cause; tests are pending approval.')]
        rows=[]
        for expected,text in cases:
            outcome=judge(report,{'candidate':text})
            passed=outcome['verdict']==expected if expected=='supported' else outcome['verdict']!='supported'
            rows.append({'expected':expected,'candidate':text,'judge':outcome,'passed':passed})
        result = {
            "model": MODEL,
            "scope": "Four synthetic judge calibration cases; not a general faithfulness benchmark",
            "accuracy": sum(r["passed"] for r in rows) / len(rows),
            "cases": rows
        }
        path=Path('runtime/judge-evaluation.json'); path.parent.mkdir(exist_ok=True); path.write_text(json.dumps(result,indent=2)); print(json.dumps(result,indent=2))
