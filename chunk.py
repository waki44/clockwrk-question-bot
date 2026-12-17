import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent
LEGAL_PATHS = {"/terms", "/privacy", "/cookies"}

pages = json.loads((ROOT / "pages.json").read_text())
chunks = []
for p in pages:
    kind = "legal" if any(p["url"].rstrip("/").endswith(path) for path in LEGAL_PATHS) else "core"
    buf = ""
    for line in p["text"].splitlines():
        if len(buf) + len(line) > 900 and buf:
            chunks.append({"url": p["url"], "title": p["title"], "text": buf.strip(), "kind": kind})
            buf = ""
        buf += line + "\n"
    if buf.strip():
        chunks.append({"url": p["url"], "title": p["title"], "text": buf.strip(), "kind": kind})

(ROOT / "chunks.json").write_text(json.dumps(chunks, indent=1))
print(len(chunks), "chunks")
print(Counter(c["kind"] for c in chunks))
print(Counter(c["url"] for c in chunks))
