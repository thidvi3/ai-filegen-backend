import shutil
from pathlib import Path
from typing import List, Dict
import numpy as np
from sklearn.cluster import DBSCAN
from utils.extractor import extract_text
from utils.embedder import Embedder
from utils.llm import LocalLLM
from config import INBOX_DIR, OUTPUT_DIR, MIN_FILE_CHARS, CLUSTER_EPS
import logging

log = logging.getLogger(__name__)

class Organizer:
    def get_files(self) -> List[Dict]:
        files = []
        for p in INBOX_DIR.rglob("*.*"):
            if p.is_file():
                text = extract_text(p)
                if len(text) >= MIN_FILE_CHARS:
                    files.append({"path": p, "name": p.name, "text": text[:8000], "ext": p.suffix})
        return files

    def embed(self, files): 
        return Embedder.encode([f["text"] for f in files])

    def cluster(self, embeddings):
        return DBSCAN(eps=CLUSTER_EPS, min_samples=1, metric='cosine').fit_predict(embeddings)

    def suggest_topic(self, cluster_files):
        sample = max(cluster_files, key=lambda f: len(f["text"]))
        return LocalLLM.suggest_topic(sample["text"])

    def move(self, file, topic):
        dest = OUTPUT_DIR / topic
        dest.mkdir(exist_ok=True)
        path = dest / file["name"]
        stem = file["path"].stem
        i = 1
        while path.exists():
            path = dest / f"{stem}_{i}{file['ext']}"
            i += 1
        shutil.move(str(file["path"]), str(path))
        return str(path.relative_to(OUTPUT_DIR))

    def organize(self):
        files = self.get_files()
        if not files: return {"status": "empty"}

        embeddings = self.embed(files)
        labels = self.cluster(embeddings)

        results = []
        for label in set(labels):
            cluster = [f for i, f in enumerate(files) if labels[i] == label]
            topic = self.suggest_topic(cluster)
            for f in cluster:
                moved = self.move(f, topic)
                results.append({"file": f["name"], "topic": topic, "moved_to": moved})

        return {"status": "done", "files": results, "clusters": len(set(labels))}