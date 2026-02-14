import json
import os
import hashlib
from datetime import datetime

import chromadb
from chromadb.utils import embedding_functions

from config import DB_DIR, MAX_MEMORIES, TOP_K

JSON_BACKUP = os.path.join(DB_DIR, "memory_backup.json")


class MemoryAgent:
    def __init__(self):
        os.makedirs(DB_DIR, exist_ok=True)
        self.client = chromadb.PersistentClient(path=os.path.join(DB_DIR, "chroma"))
        self.embed_fn = embedding_functions.DefaultEmbeddingFunction()
        self.collection = self.client.get_or_create_collection(
            name="memories",
            embedding_function=self.embed_fn,
            metadata={"hnsw:space": "cosine"},
        )
        if not os.path.exists(JSON_BACKUP):
            with open(JSON_BACKUP, "w") as f:
                json.dump([], f)

    def _hash(self, text: str) -> str:
        return hashlib.md5(text.encode()).hexdigest()

    def store(self, content: str, source: str, filename: str) -> bool:
        """Store a memory chunk. Returns True if stored, False if duplicate."""
        if not content or not content.strip():
            return False

        cid = self._hash(content)
        if self.collection.get(ids=[cid])["ids"]:
            return False  # duplicate

        ts = str(datetime.now())
        try:
            self.collection.add(
                documents=[content[:2000]],
                metadatas=[{"source": source, "filename": filename, "timestamp": ts}],
                ids=[cid],
            )
        except Exception as e:
            if "timed out" in str(e).lower():
                print("[Memory] Embedding model still loading — retrying in 5s...")
                import time; time.sleep(5)
                self.collection.add(
                    documents=[content[:2000]],
                    metadatas=[{"source": source, "filename": filename, "timestamp": ts}],
                    ids=[cid],
                )
            else:
                raise

        # JSON backup + cap enforcement
        entry = {"id": cid, "timestamp": ts, "source": source,
                 "filename": filename, "content": content[:2000]}
        with open(JSON_BACKUP, "r") as f:
            data = json.load(f)
        data.append(entry)
        if len(data) > MAX_MEMORIES:
            data = data[-MAX_MEMORIES:]
        with open(JSON_BACKUP, "w") as f:
            json.dump(data, f, indent=2)

        return True

    def find_related(self, query: str, n: int = TOP_K, exclude_filename: str = "") -> list:
        """Semantic search - returns most relevant past memories."""
        count = self.collection.count()
        if count == 0:
            return []

        results = self.collection.query(query_texts=[query], n_results=min(n * 2, count))
        memories = []
        for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
            if meta.get("filename") == exclude_filename:
                continue  # skip chunks from the current file
            memories.append({"content": doc, "source": meta["source"],
                              "filename": meta.get("filename", ""),
                              "timestamp": meta["timestamp"]})
            if len(memories) >= n:
                break
        return memories

    def count(self) -> int:
        return self.collection.count()
