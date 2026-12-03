import sqlite3, json
from pathlib import Path
from .config import DB_PATH

class Store:
    def __init__(self,path=DB_PATH):
        self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.connect() as c:
            c.execute('CREATE TABLE IF NOT EXISTS incidents (id TEXT PRIMARY KEY, report TEXT NOT NULL, status TEXT NOT NULL)')
    def connect(self):
        return sqlite3.connect(self.path, timeout=10)
    def save(self, report):
        with self.connect() as c:
            c.execute('INSERT INTO incidents VALUES (?,?,?)',(report['id'],json.dumps(report),report['approval_status']))
    def get(self,id):
        with self.connect() as c:
            row=c.execute('SELECT report FROM incidents WHERE id=?',(id,)).fetchone()
        return json.loads(row[0]) if row else None
    def history(self, limit=10):
        with self.connect() as c:
            rows=c.execute('SELECT report FROM incidents ORDER BY rowid DESC LIMIT ?',(limit,)).fetchall()
        return [json.loads(row[0]) for row in rows]
    def decide(self,id,approved):
        from .qa import run_tests
        with self.connect() as c:
            c.execute('BEGIN IMMEDIATE')
            row=c.execute('SELECT report,status FROM incidents WHERE id=?',(id,)).fetchone()
            if not row: raise KeyError(id)
            if row[1]!='pending': raise ValueError('Decision already recorded')
            r=json.loads(row[0]); r['approval_status']='approved' if approved else 'rejected'
            r['test_results']=run_tests(r['test_cases']) if approved else []
            c.execute('UPDATE incidents SET report=?,status=? WHERE id=?',(json.dumps(r),r['approval_status'],id))
        return r
