from pathlib import Path
import os
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / '.env')
DB_PATH = Path(os.getenv('SENTRIFORGE_DB', str(ROOT / 'runtime' / 'incidents.db')))
MODEL = os.getenv('GROQ_MODEL', 'openai/gpt-oss-20b')
