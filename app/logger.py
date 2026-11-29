"""Append-only interaction log; no audio, IP address or phone number is stored."""
import json,time,uuid
from . import config
def _write(name,record):
    if not config.LOG_QUERIES: return
    try:
        config.LOG_DIR.mkdir(parents=True,exist_ok=True)
        with open(config.LOG_DIR/name,'a',encoding='utf-8') as fh: fh.write(json.dumps(record,ensure_ascii=False)+'\n')
    except OSError: pass
def log_interaction(query,lang,result,latency_ms):
    iid=uuid.uuid4().hex[:12]
    _write('interactions.jsonl',{'id':iid,'ts':int(time.time()),'lang':lang,'query':query,'intent':result.get('intent'),'decision':result.get('decision'),'reason':result.get('reason'),'source':(result.get('source') or {}).get('name'),'confidence':result.get('confidence'),'latency_ms':latency_ms})
    return iid
def log_feedback(interaction_id,rating): _write('feedback.jsonl',{'id':interaction_id,'ts':int(time.time()),'rating':rating})
