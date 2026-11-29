"""Speech-to-text via Groq hosted Whisper API (optional integration)."""
import json, math, uuid, urllib.error, urllib.request
from . import config
URL='https://api.groq.com/openai/v1/audio/transcriptions'
class ASRError(Exception): pass
def _multipart(fields,file_field,filename,content_type,data):
    boundary=uuid.uuid4().hex; parts=[]
    for k,v in fields.items(): parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    parts.append((f'--{boundary}\r\nContent-Disposition: form-data; name="{file_field}"; filename="{filename}"\r\nContent-Type: {content_type}\r\n\r\n').encode()+data+b'\r\n')
    parts.append(f'--{boundary}--\r\n'.encode())
    return b''.join(parts),f'multipart/form-data; boundary={boundary}'
def confidence_from_segments(segments):
    if not segments: return 0.0
    avg=sum(s.get('avg_logprob',-1.0) for s in segments)/len(segments)
    no_speech=max(s.get('no_speech_prob',0.0) for s in segments)
    return max(0.0,min(1.0,math.exp(avg)*(1-no_speech)))
def transcribe(audio,filename='voice.webm',content_type='audio/webm',lang='hi',prompt=''):
    if not config.GROQ_API_KEY: raise ASRError('GROQ_API_KEY is not set. Voice input needs it; text input still works.')
    fields={'model':config.GROQ_ASR_MODEL,'response_format':'verbose_json','temperature':'0'}
    if lang in config.SUPPORTED_LANGS: fields['language']=lang
    if prompt: fields['prompt']=prompt
    body,ctype=_multipart(fields,'file',filename,content_type,audio)
    req=urllib.request.Request(URL,data=body,method='POST',headers={'Authorization':f'Bearer {config.GROQ_API_KEY}','Content-Type':ctype,'User-Agent':'KisanSetuAI/0.1'})
    try:
        with urllib.request.urlopen(req,timeout=30) as resp: result=json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc: raise ASRError(f'speech service error {exc.code}') from exc
    except Exception as exc: raise ASRError('speech service unavailable') from exc
    return (result.get('text') or '').strip(),confidence_from_segments(result.get('segments') or [])
