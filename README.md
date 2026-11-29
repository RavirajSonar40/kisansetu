# KisanSetu AI

A voice-first, multilingual agricultural assistant prototype for Indian farmers. The supplied prototype accepts text questions in English, Hindi and Marathi, retrieves a small local agricultural knowledge base, and exposes optional weather, mandi-price, speech-to-text and text-to-speech integrations.

> **Important:** This repository is a student/demo prototype, not a production agricultural advisory service. The bundled crop passages are sample content and have not been independently verified by ICAR, an agricultural university or a KVK. Replace and review them with approved, region-specific advisories before real-world use. Do not use this prototype to decide pesticide or fertiliser dosages.

## Implemented in this repository

- FastAPI backend with `GET /health` and `POST /ask`.
- Rule-based intent and crop recognition for English, Hindi, Marathi and common transliterations.
- BM25 lexical retrieval with crop and content-type filters. Dense embeddings, RRF fusion and cross-encoder reranking are **not implemented** in this prototype.
- Refusal guard for chemical dosage questions.
- Optional Open-Meteo weather lookup (no API key required).
- Optional Agmarknet/data.gov.in mandi lookup (requires `MANDI_API_KEY`).
- Optional Groq Whisper ASR (`GROQ_API_KEY`) and gTTS speech synthesis.
- JSONL interaction/feedback logging; no audio, phone number or IP address is stored by the logger.
- 21 trilingual demo passages and a crop alias catalogue.

## Quick start (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

## Quick start (Linux/macOS)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API documentation. Health check: `http://127.0.0.1:8000/health`.

## Example requests

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"query":"When should I water wheat?","lang":"en"}'
```

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"query":"मेरी कपास की पत्तियाँ पीली हो रही हैं","lang":"hi"}'
```

For weather, provide a location:

```json
{"query":"weather forecast","lang":"en","location":"Pune"}
```

For mandi price lookup, provide a commodity query and mandi/district in `location`. Set `MANDI_API_KEY` in `.env`. `DEMO_MODE=1` enables clearly labelled synthetic demo prices only when no API key is set; keep it off for real use.

## Environment variables

See `.env.example`. Never commit `.env`, API keys, farmer contact details or private recordings.

## Project structure

```text
kisansetu-ai/
├── app/
│   ├── data/              # Crop aliases and 20 sample passages
│   ├── tools/             # Weather, mandi and HTTP helpers
│   ├── asr.py             # Optional Groq Whisper transcription
│   ├── config.py          # Environment configuration
│   ├── i18n.py            # English, Hindi and Marathi strings
│   ├── logger.py          # Privacy-minimised JSONL logs
│   ├── main.py            # FastAPI application and /ask endpoint
│   ├── retrieval.py       # BM25 lexical retrieval
│   ├── textutil.py        # Tokenisation helpers
│   ├── tts.py             # Optional gTTS synthesis
│   └── understand.py      # Intent and crop detection
├── docs/                  # Architecture and setup notes
├── tests/                 # Basic unit tests
├── .env.example
├── .gitignore
└── requirements.txt
```

## Current limitations / next steps

1. Replace sample knowledge passages with source-approved ICAR/state agricultural university/KVK content, including source URL, publication date, region, language and review status.
2. The current retriever is BM25 only. Add multilingual embeddings, vector storage, Reciprocal Rank Fusion and a cross-encoder reranker before describing the system as hybrid RAG.
3. Add native-speaker-reviewed Hindi/Marathi evaluations, ASR word error rate, retrieval Recall@5, answer faithfulness and safe-refusal tests.
4. The WhatsApp Business webhook/channel, user consent/session management, background jobs and admin dashboard are not included yet.
5. Add production-grade authentication, rate limiting, monitoring, data-retention controls and expert approval workflow before deployment.

## GitHub upload

```bash
git init
git add .
git commit -m "Initial KisanSetu AI prototype"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repository>.git
git push -u origin main
```

## Disclaimer

KisanSetu AI provides general informational responses only. It is not a substitute for a qualified agronomist or local agricultural extension service. For uncertain crop symptoms or chemical decisions, consult a nearby Krishi Vigyan Kendra (KVK) or the Kisan Call Centre (1800-180-1551).
