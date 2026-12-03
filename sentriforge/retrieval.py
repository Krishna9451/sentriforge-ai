from functools import lru_cache
import os
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from .config import ROOT

class KnowledgeBase:
    def __init__(self, backend='tfidf'):
        self.docs = [(p.stem,p.read_text(encoding='utf-8')) for p in sorted((ROOT/'knowledge').glob('*.md'))]
        texts=[t for _,t in self.docs]
        self.backend=backend
        if backend=='semantic':
            import faiss
            from sentence_transformers import SentenceTransformer
            self.model=SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
            vectors=self.model.encode(texts,normalize_embeddings=True).astype('float32')
            self.index=faiss.IndexFlatIP(vectors.shape[1]); self.index.add(vectors)
        elif backend=='tfidf':
            self.vectorizer=TfidfVectorizer(ngram_range=(1,2),stop_words='english')
            self.matrix=self.vectorizer.fit_transform(texts)
        else:
            raise ValueError('RETRIEVAL_BACKEND must be tfidf or semantic')
    def search(self, query, k=3):
        k=min(max(int(k),1),len(self.docs))
        if self.backend=='semantic':
            scores,indices=self.index.search(self.model.encode([query],normalize_embeddings=True).astype('float32'),k)
            pairs=zip(indices[0],scores[0])
        else:
            scores=(self.matrix @ self.vectorizer.transform([query]).T).toarray().ravel()
            pairs=[(i,scores[i]) for i in np.argsort(-scores)[:k]]
        return [{'source':self.docs[i][0], 'text':self.docs[i][1].strip(), 'score':round(float(s),4)} for i,s in pairs if i>=0 and s>0]

@lru_cache(maxsize=2)
def get_kb(backend=None):
    return KnowledgeBase(backend or os.getenv('RETRIEVAL_BACKEND','tfidf'))
