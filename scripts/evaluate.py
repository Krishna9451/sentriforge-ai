import json
from pathlib import Path
from sentriforge.evals import run_evals
if __name__=='__main__':
    result=run_evals()
    target=Path('runtime/evaluation.json'); target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(result,indent=2))
    print(json.dumps(result['metrics'],indent=2)); print(json.dumps(result['ml'],indent=2)); print(f'Saved to {target}')
