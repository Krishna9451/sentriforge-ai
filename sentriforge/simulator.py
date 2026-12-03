import numpy as np
from .schemas import Reading

FEATURES = ['temperature', 'pressure', 'cpu', 'packet_loss', 'latency']
SCENARIOS = ['normal', 'overheat', 'network', 'overload', 'pressure', 'mixed']
LIMITS = {'temperature': 85, 'pressure': 65, 'cpu': 90, 'packet_loss': 5, 'latency': 250}
UNITS = {'temperature':'°C','pressure':'psi','cpu':'%','packet_loss':'%','latency':'ms'}
BASE = np.array([62, 42, 48, 0.7, 55])
NOISE = np.array([6, 5, 13, .8, 22])
SHIFTS = {'normal':[0,0,0,0,0], 'overheat':[30,0,8,0,0], 'network':[0,0,0,12,330], 'overload':[5,0,48,0,130], 'pressure':[0,32,0,0,0], 'mixed':[32,26,46,10,310]}

def sample(scenario='mixed', seed=42):
    rng = np.random.default_rng(seed)
    x = BASE + rng.normal(0, NOISE) + SHIFTS[scenario]
    x = np.clip(x, [0,0,0,0,0], [250,250,100,100,10000])
    return Reading(**dict(zip(FEATURES, np.round(x,2))))

def dataset(n, seed):
    rng = np.random.default_rng(seed)
    kinds = rng.choice(SCENARIOS, n, p=[.55,.09,.09,.09,.09,.09])
    rows = [list(sample(k, int(rng.integers(0, 2**31))).model_dump().values()) for k in kinds]
    return np.asarray(rows), (kinds != 'normal').astype(int)

def violations(reading):
    return [k for k,v in reading.model_dump().items() if v > LIMITS[k]]

def logs(reading):
    bad = violations(reading)
    return [{'level':'WARN' if k in bad else 'INFO', 'message':f'{k}: {v} {UNITS[k]} (demo limit {LIMITS[k]})'} for k,v in reading.model_dump().items()]
