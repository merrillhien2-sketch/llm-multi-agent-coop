from typing import List, Dict, Any, Optional
import numpy as np
import json


class RAGManager:
    def __init__(self, embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2", vector_db_path: Optional[str] = None):
        self.embedding_model = embedding_model
        self.vector_db_path = vector_db_path
        self.tokenizer = None
        self.model = None
        self.index = None
        self.documents = []
        self._init_index()

    def _init_index(self):
        import faiss
        from transformers import AutoTokenizer, AutoModel

        self.tokenizer = AutoTokenizer.from_pretrained(self.embedding_model)
        self.model = AutoModel.from_pretrained(self.embedding_model)
        self.model.eval()
        if self.vector_db_path and self._load_index():
            pass
        else:
            self.index = faiss.IndexFlatL2(384)

    def _load_index(self) -> bool:
        import faiss
        try:
            self.index = faiss.read_index(self.vector_db_path)
            meta_path = self.vector_db_path.replace(".index", "_meta.json")
            with open(meta_path, 'r', encoding='utf-8') as f:
                self.documents = json.load(f)
            return True
        except:
            return False

    def _save_index(self):
        if self.vector_db_path and self.index:
            import faiss
            faiss.write_index(self.index, self.vector_db_path)
            meta_path = self.vector_db_path.replace(".index", "_meta.json")
            with open(meta_path, 'w', encoding='utf-8') as f:
                json.dump(self.documents, f)

    def _get_embedding(self, text: str) -> np.ndarray:
        import torch
        inputs = self.tokenizer(text, return_tensors="pt", padding=True, truncation=True)
        with torch.no_grad():
            outputs = self.model(**inputs)
        embeddings = outputs.last_hidden_state[:, 0, :].cpu().numpy()
        return embeddings[0]

    def add_documents(self, documents: List[str], metadata: Optional[List[Dict[str, Any]]] = None):
        metadata = metadata if metadata else [{} for _ in documents]
        for doc, meta in zip(documents, metadata):
            embedding = self._get_embedding(doc)
            self.index.add(np.array([embedding]))
            self.documents.append({"content": doc, "metadata": meta})
        self._save_index()

    def retrieve(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        if self.index is None or self.index.ntotal == 0:
            return []

        query_embedding = self._get_embedding(query)
        distances, indices = self.index.search(np.array([query_embedding]), top_k)

        results = []
        for idx, dist in zip(indices[0], distances[0]):
            if idx < len(self.documents):
                results.append({
                    "content": self.documents[idx]["content"],
                    "metadata": self.documents[idx]["metadata"],
                    "distance": float(dist)
                })
        return results

    def build_context(self, query: str, top_k: int = 3) -> str:
        results = self.retrieve(query, top_k)
        if not results:
            return ""
        context = "\n\n".join([f"[Doc {i+1}] {r['content']}" for i, r in enumerate(results)])
        return context

    def get_document_count(self) -> int:
        return len(self.documents)

    def clear(self):
        import faiss
        self.index = faiss.IndexFlatL2(384)
        self.documents = []
        self._save_index()


def create_rag_manager(embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2", vector_db_path: Optional[str] = None) -> RAGManager:
    return RAGManager(embedding_model=embedding_model, vector_db_path=vector_db_path)
