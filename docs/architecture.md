# Architecture and implementation status

```text
Farmer text query
       |
       v
FastAPI /ask --> language + intent/entity rules
                         |
          +--------------+-------------------+
          |              |                   |
       Crop/scheme     Weather             Mandi
          |              |                   |
      BM25 search    Open-Meteo       data.gov.in API
          |              |                   |
          +--------------+-------------------+
                         |
                  safety/refusal
                         |
                 answer + source
                         |
                  JSONL log record
```

Optional voice modules are available separately: `app/asr.py` sends audio to Groq Whisper and `app/tts.py` synthesises speech with gTTS. The current HTTP API accepts text only; a complete WhatsApp voice-note upload/download pipeline is not implemented.

## Safety decisions

- Chemical dosage-style questions are refused by a rule-based guard.
- Crop answers are restricted to a recognised crop and retrieved passage.
- Unknown/out-of-scope questions receive a fallback rather than a generated guess.
- Live weather and price data are fetched at request time, not placed in the static passage index.
- Demo mandi prices are synthetic and visibly labelled.

## Known prototype gaps

The technical blueprint describes dense embeddings + BM25 + Reciprocal Rank Fusion + cross-encoder reranking, LLM grounding, WhatsApp integration, translation models and evaluation. Those are roadmap items, not completed components in this code snapshot. The current implementation uses lexical BM25 and deterministic templates.
