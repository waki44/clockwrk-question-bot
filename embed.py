"""Build Gemini embeddings for chunks.json.

Run once after adding GEMINI_API_KEY to .env:
    python embed.py

The key is read from .env/environment and is never written to embeddings.json.
"""
import hashlib
import json
import math
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).parent
MODEL = os.environ.get("EMBEDDING_MODEL", "gemini-embedding-001")
DIMENSIONS = int(os.environ.get("EMBEDDING_DIMENSIONS", "768"))
BATCH_SIZE = 20
BATCH_DELAY_SECONDS = 13  # stay below Gemini free-tier 100 embed requests/minute
PARTIAL_FILE = ROOT / "embeddings.partial.json"


def load_env():
    p = ROOT / ".env"
    if p.exists():
        for line in p.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def chunk_hash(chunk):
    raw = f"{chunk['url']}\n{chunk['kind']}\n{chunk['text']}".encode()
    return hashlib.sha256(raw).hexdigest()


def normalise(values):
    norm = math.sqrt(sum(v * v for v in values)) or 1.0
    return [round(v / norm, 8) for v in values]


def embed_batch(api_key, chunks):
    requests = []
    for chunk in chunks:
        requests.append({
            "model": f"models/{MODEL}",
            "content": {"parts": [{"text": f"{chunk['title']}\n{chunk['text']}"}]},
            "embedContentConfig": {
                "taskType": "RETRIEVAL_DOCUMENT",
                "title": chunk["title"],
                "outputDimensionality": DIMENSIONS,
            },
        })
    body = json.dumps({"requests": requests}).encode()
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:batchEmbedContents",
        data=body,
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
    )
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=60) as response:
                data = json.loads(response.read())
            vectors = [item["values"] for item in data["embeddings"]]
            if len(vectors) != len(chunks):
                raise RuntimeError(f"Expected {len(chunks)} embeddings, got {len(vectors)}")
            return [normalise(v) for v in vectors]
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode(errors="replace")[:500]
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 4:
                raise RuntimeError(f"Gemini embedding request failed ({exc.code}): {detail}") from exc
            wait = 65 if exc.code == 429 else 2 ** attempt
            print(f"Rate limit/server error ({exc.code}); waiting {wait} seconds...")
            time.sleep(wait)


def main():
    load_env()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("GEMINI_API_KEY missing. Copy .env.example to .env and add your key there.")
    chunks = json.loads((ROOT / "chunks.json").read_text())
    kinds = {}
    for chunk in chunks:
        kinds[chunk["kind"]] = kinds.get(chunk["kind"], 0) + 1
    print(f"Chunks: {len(chunks)} ({kinds})")
    hashes = [chunk_hash(c) for c in chunks]
    vectors = []
    if PARTIAL_FILE.exists():
        try:
            partial = json.loads(PARTIAL_FILE.read_text())
            if (partial.get("model") == MODEL and partial.get("dimensions") == DIMENSIONS
                    and partial.get("chunk_hashes") == hashes):
                vectors = partial.get("vectors", [])[:len(chunks)]
                if vectors:
                    print(f"Resuming from checkpoint: {len(vectors)}/{len(chunks)} already embedded")
        except Exception:
            vectors = []
    for start in range(len(vectors), len(chunks), BATCH_SIZE):
        batch = chunks[start:start + BATCH_SIZE]
        vectors.extend(embed_batch(api_key, batch))
        PARTIAL_FILE.write_text(json.dumps({
            "model": MODEL, "dimensions": DIMENSIONS,
            "chunk_hashes": hashes, "vectors": vectors,
        }))
        print(f"Embedded {len(vectors)}/{len(chunks)}")
        if len(vectors) < len(chunks):
            time.sleep(BATCH_DELAY_SECONDS)
    output = {
        "model": MODEL,
        "dimensions": DIMENSIONS,
        "chunk_hashes": [chunk_hash(c) for c in chunks],
        "vectors": vectors,
    }
    (ROOT / "embeddings.json").write_text(json.dumps(output))
    PARTIAL_FILE.unlink(missing_ok=True)
    print(f"Saved embeddings.json ({len(vectors)} vectors x {DIMENSIONS} dimensions)")


if __name__ == "__main__":
    main()
