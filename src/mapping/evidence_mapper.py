import hashlib
import json
import os
from typing import Tuple

import pandas as pd
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# optional FAISS for fast vector search
try:
    import faiss
except Exception:
    faiss = None


MODEL_NAME = 'all-MiniLM-L6-v2'
CACHE_DIR = Path('.cache') / 'embeddings'


def _fingerprint_texts(texts: pd.Series) -> str:
    joined = '\n'.join(texts.fillna('').astype(str).tolist())
    return hashlib.sha1(joined.encode('utf-8')).hexdigest()


def _ensure_cache_dir(root: Path) -> Path:
    cache_root = root / CACHE_DIR
    cache_root.mkdir(parents=True, exist_ok=True)
    return cache_root


def embed_texts_cached(model: SentenceTransformer, texts: pd.Series, cache_path: Path) -> Tuple[np.ndarray, str]:
    """Compute or load cached embeddings for a Series of texts.

    Returns (embeddings, fingerprint)
    """
    fingerprint = _fingerprint_texts(texts)
    meta_file = cache_path / 'meta.json'
    emb_file = cache_path / 'embeddings.npy'

    if emb_file.exists() and meta_file.exists():
        try:
            with open(meta_file, 'r', encoding='utf-8') as f:
                meta = json.load(f)
            if meta.get('fingerprint') == fingerprint and meta.get('model') == MODEL_NAME:
                embeddings = np.load(emb_file)
                return embeddings, fingerprint
        except Exception:
            pass

    texts_list = texts.fillna('').astype(str).tolist()
    embeddings = model.encode(texts_list, convert_to_numpy=True, show_progress_bar=False)
    np.save(emb_file, embeddings)
    with open(meta_file, 'w', encoding='utf-8') as f:
        json.dump({'fingerprint': fingerprint, 'model': MODEL_NAME}, f)
    return embeddings, fingerprint


def map_requirements_to_evidence(
    requirements_df: pd.DataFrame,
    evidence_df: pd.DataFrame,
    top_k: int = 5,
    similarity_threshold: float = 0.0,
    root: Path = Path('.'),
) -> pd.DataFrame:
    """Map each requirement to top_k most similar evidence items using cosine similarity.

    Uses embedding cache under `.cache/embeddings` keyed by fingerprint of texts + model.

    Returns DataFrame with columns: requirement_id, evidence_id, similarity
    """
    model = SentenceTransformer(MODEL_NAME)

    req_texts = requirements_df['requirement_text']
    ev_texts = evidence_df['description']

    cache_root = _ensure_cache_dir(root)
    req_cache = cache_root / 'requirements'
    ev_cache = cache_root / 'evidence'
    req_cache.mkdir(parents=True, exist_ok=True)
    ev_cache.mkdir(parents=True, exist_ok=True)

    req_emb, req_fp = embed_texts_cached(model, req_texts, req_cache)
    ev_emb, ev_fp = embed_texts_cached(model, ev_texts, ev_cache)

    rows = []

    # If faiss is available, build or load an index for fast nearest-neighbor search
    use_faiss = faiss is not None
    index_path = None
    index = None
    if use_faiss:
        index_dir = cache_root / 'faiss'
        index_dir.mkdir(parents=True, exist_ok=True)
        index_path = index_dir / f"index_{ev_fp}.index"

        # normalize embeddings to unit vectors for cosine similarity via inner product
        def _normalize(x: np.ndarray) -> np.ndarray:
            norms = np.linalg.norm(x, axis=1, keepdims=True)
            norms[norms == 0] = 1e-9
            return x / norms

        ev_emb_norm = _normalize(ev_emb.astype('float32'))
        req_emb_norm = _normalize(req_emb.astype('float32'))

        if index_path.exists():
            try:
                index = faiss.read_index(str(index_path))
            except Exception:
                index = None

        if index is None:
            index = faiss.IndexFlatIP(ev_emb_norm.shape[1])
            index.add(ev_emb_norm)
            if index_path is not None:
                try:
                    faiss.write_index(index, str(index_path))
                except Exception:
                    pass

        # perform search
        D, I = index.search(req_emb_norm, top_k)
        # D contains inner products == cosine similarity because of normalization
        for i, req_id in enumerate(requirements_df['requirement_id']):
            for j in range(top_k):
                idx = int(I[i, j])
                similarity = float(D[i, j])
                if idx < 0:
                    continue
                if similarity >= similarity_threshold:
                    rows.append({
                        'requirement_id': req_id,
                        'evidence_id': evidence_df.iloc[idx]['evidence_id'],
                        'similarity': similarity,
                    })
    else:
        # fallback to sklearn cosine similarity
        sims = cosine_similarity(req_emb, ev_emb)
        for i, req_id in enumerate(requirements_df['requirement_id']):
            # argsort descending
            top_idxs = np.argsort(sims[i])[::-1][:top_k]
            for idx in top_idxs:
                similarity = float(sims[i, idx])
                if similarity >= similarity_threshold:
                    rows.append({
                        'requirement_id': req_id,
                        'evidence_id': evidence_df.iloc[idx]['evidence_id'],
                        'similarity': similarity,
                    })

    if not rows:
        # return empty dataframe with schema
        return pd.DataFrame(columns=['requirement_id', 'evidence_id', 'similarity'])

    return pd.DataFrame(rows)


def main():
    root = Path(__file__).resolve().parents[2]
    req_file = root / 'requirements.csv'
    ev_file = root / 'sample_data' / 'evidence_artifacts.csv'

    requirements_df = pd.read_csv(req_file)
    evidence_df = pd.read_csv(ev_file)

    # prepare evidence_df to match expected schema
    evidence_df['description'] = evidence_df.get('evidence_summary').fillna(evidence_df.get('requirement_description'))

    links = map_requirements_to_evidence(requirements_df, evidence_df, top_k=1)

    out_file = root / 'requirement_evidence_links.csv'
    links.to_csv(out_file, index=False)

    print(f"✓ Mapped {len(requirements_df)} requirements to evidence. Output: {out_file.name}")
    print(links.head(10).to_string(index=False))


if __name__ == '__main__':
    main()
