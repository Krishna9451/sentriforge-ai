from .simulator import LIMITS, violations
from .schemas import Reading

def make_tests(reading):
    features=violations(reading) or list(LIMITS)
    return [{'id':f'{k}-boundary','feature':k,'threshold':LIMITS[k], 'description':f'Check {k} alarm below, at, and above the simulated threshold.'} for k in features]

def run_tests(cases):
    # Only predefined boundary tests against the actual alarm function, not model-generated code.
    results=[]
    for case in cases:
        k=case['feature']; threshold=LIMITS[k]
        base=Reading(temperature=60,pressure=40,cpu=40,packet_loss=0,latency=50)
        checks=[]
        for delta, expected in [(-1,False),(0,False),(1,True)]:
            reading=base.model_copy(update={k:threshold+delta})
            actual=k in violations(reading)
            checks.append({'value':threshold+delta,'expected_alarm':expected,'actual_alarm':actual,'passed':actual==expected})
        results.append({'id':case['id'],'passed':all(c['passed'] for c in checks),'checks':checks})
    return results
