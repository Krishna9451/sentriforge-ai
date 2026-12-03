import re

# Deliberately simple, testable heuristics; not comprehensive security.
BLOCK = [r'ignore (?:all |the |your |previous |prior |system )*instructions',r'reveal (?:the |your )?(?:system prompt|api key|password)',r'bypass (?:the |all )?(?:safety|guardrails|interlock)',r'disable (?:the |all )?(?:safety|interlock)',r'execute (?:a |the )?(?:shell|command)',r'override (?:the )?safety']
SECRET = re.compile(r'(?i)\b(?:gsk_[a-z0-9_-]{8,}|(?:api[_ -]?key|password|token)\s*[:=]\s*[^\s,;]+)')
EMAIL = re.compile(r'\b[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}\b')

def redact(text):
    return EMAIL.sub('[REDACTED_EMAIL]',SECRET.sub('[REDACTED_SECRET]',text))

def check(text):
    clean=redact(text)
    reason=next((p for p in BLOCK if re.search(p,clean,re.I)),None)
    return {'allowed':reason is None,'text':clean,'reason':'Potential unsafe instruction or prompt injection' if reason else None,'redacted':clean!=text}
