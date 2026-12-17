# Clockwrk Question Bot

A small chat bot that answers visitor questions only from the public pages of clockwrk.io, with source links. If the pages do not cover a question, it says so and suggests booking a free call. Off-topic and prompt-injection style messages get a short polite refusal.

## Run
```
python app.py
```
Open http://localhost:8000 and use the chat bubble. No dependencies, Python 3 only. It runs fully without any API key: local BM25 search over the collected pages plus extractive answers (14/15 on the test script, $0 per question).

Optional upgrade: copy `.env.example` to `.env`, add `GEMINI_API_KEY`, then build embeddings once:
```
python embed.py
```
This creates `embeddings.json` (242 vectors, model/dimension metadata and chunk hashes; no API key inside). With embeddings and a key, retrieval is hybrid BM25 + semantic search and answers can be generated. Without them it falls back to BM25 and extractive answers. Never commit `.env`.

Drop the widget into any page:
```html
<script src="http://localhost:8000/widget.js"></script>
```

## How it works
- `collect.py` collects text from 17 public pages (home, services, book-a-call, referral, guides, terms, privacy, cookies).
- `chunk.py` splits pages into ~900-character chunks, each keeping its source URL.
- Chunks are tagged core (136) or legal (106). Legal chunks are only searched for policy questions, so legal text does not crowd out pricing/services answers.
- Retrieval is hybrid BM25 + Gemini embeddings (`gemini-embedding-001`, 768 dimensions) when `embeddings.json` and a key are present, with BM25 fallback otherwise. Legal chunks are excluded unless the question is about policy/legal topics. Answers are grounded in retrieved chunks and cite source pages.
- The widget uses a newspaper editorial style (cream paper, serif headline, black text, lime highlights), rounded, mobile friendly, and streams answers token by token (SSE).

## Tests
```
python test_bot.py
```
15 questions including off-topic, injection and unanswerable ones. Reports pass count and rough cost per question.

## Choices and improvements
Pages are split by lines into ~900-char chunks so pricing/FAQ blocks stay together. Answers are kept to the pages by retrieving first and instructing the model to use only those sources, with a refusal path when retrieval is weak. Next improvements: a proper vector store for larger corpora, reranking, and analytics on unanswered questions.
