"""KisanSetu AI FastAPI prototype. Text-first endpoint; voice helpers are optional."""
import time
from fastapi import FastAPI
from pydantic import BaseModel, Field
from . import config
from .i18n import t
from .logger import log_interaction
from .retrieval import Retriever
from .understand import understand, crop_tokens
from .textutil import tokenize
from .tools.weather import fetch_weather
from .tools.mandi import fetch_price
from .tools.http import ToolError

app=FastAPI(title='KisanSetu AI',version='0.1.0',description='Voice-first multilingual agricultural assistant prototype')
retriever=Retriever()
class AskRequest(BaseModel):
    query: str=Field(min_length=2,max_length=1000)
    lang: str='en'
    location: str|None=None
class AskResponse(BaseModel):
    answer: str
    decision: str
    intent: str
    confidence: float
    source: dict|None=None
    interaction_id: str|None=None

def _language(query, requested):
    if requested in config.SUPPORTED_LANGS: return requested
    if any('\u0900'<=c<='\u097f' for c in query): return 'hi'
    return 'en'

def answer_query(query: str, lang: str='en', location: str|None=None):
    lang=_language(query,lang); u=understand(query)
    if u.dosage_query:
        return {'answer':t(lang,'dosage'),'decision':'refuse','intent':u.intent,'confidence':1.0,'reason':'chemical_dosage_safety'}
    if u.intent=='weather':
        if not location:
            return {'answer':t(lang,'ask_location'),'decision':'ask_clarification','intent':'weather','confidence':0.0,'reason':'missing_location'}
        try:
            w=fetch_weather(location=location)
            days='; '.join(f"{d['date']}: {d['tmax']}°/{d['tmin']}°C, rain {d['rain_mm']} mm" for d in w['days'])
            msg=f"{w['place']}: {w['temp']}°C. {days}. Source: Open-Meteo; data as of {w['as_of']}."
            return {'answer':msg,'decision':'answer','intent':'weather','confidence':0.9,'source':{'name':'Open-Meteo','url':'https://open-meteo.com'},'reason':'live_tool_result'}
        except ToolError:
            return {'answer':t(lang,'tool_down'),'decision':'refuse','intent':'weather','confidence':0.0,'reason':'weather_tool_unavailable'}
    if u.intent=='price':
        crop=u.crop
        if not crop:
            return {'answer':t(lang,'ask_crop'),'decision':'ask_clarification','intent':'price','confidence':0.0,'reason':'missing_commodity'}
        market=location
        if not market:
            return {'answer':t(lang,'ask_market'),'decision':'ask_clarification','intent':'price','confidence':0.0,'reason':'missing_market'}
        try:
            from .understand import CROPS
            price=fetch_price(CROPS[crop]['mandi'],market)
            if not price: return {'answer':t(lang,'no_price',commodity=CROPS[crop]['name'][lang],market=market),'decision':'refuse','intent':'price','confidence':0.0,'reason':'no_price_record'}
            prefix='SAMPLE DATA — ' if price.get('sample') else ''
            msg=f"{prefix}{price['commodity']} at {price['market']} on {price['date']}: modal Rs {price['modal']}/quintal (min {price['min']}, max {price['max']}). Source: {price['source']}."
            return {'answer':msg,'decision':'answer','intent':'price','confidence':0.9,'source':{'name':price['source']},'reason':'live_tool_result'}
        except ToolError:
            return {'answer':t(lang,'tool_down'),'decision':'refuse','intent':'price','confidence':0.0,'reason':'mandi_tool_unavailable'}
    if u.intent=='scheme':
        hits=retriever.search(query,kind='scheme',k=3)
    elif u.intent=='crop':
        if not u.crop:
            return {'answer':t(lang,'ask_crop'),'decision':'ask_clarification','intent':'crop','confidence':0.0,'reason':'missing_crop'}
        hits=retriever.search(query,kind='crop',crop=u.crop,k=3,ignore=crop_tokens(u.tokens))
        if not hits or max(h.coverage for h in hits)<0.08:
            crop_name=__import__('app.understand',fromlist=['CROPS']).CROPS[u.crop]['name'][lang]
            return {'answer':t(lang,'ask_topic',crop=crop_name),'decision':'ask_clarification','intent':'crop','confidence':0.0,'reason':'topic_unclear'}
    else:
        return {'answer':t(lang,'greeting_scope'),'decision':'refuse','intent':'other','confidence':0.0,'reason':'out_of_scope'}
    if not hits or hits[0].confidence<0.08:
        return {'answer':t(lang,'not_sure'),'decision':'refuse','intent':u.intent,'confidence':0.0,'reason':'insufficient_evidence'}
    p=hits[0].passage; text=p['text'].get(lang) or p['text']['en']
    source=p.get('source') or {}
    note=source.get('note')
    answer=f"{text} Source: {source.get('name','Unknown source')}."
    if note: answer+=f" Note: {note}"
    return {'answer':answer,'decision':'answer','intent':u.intent,'confidence':round(hits[0].confidence,3),'source':source,'reason':'retrieved_passage'}

@app.get('/health')
def health(): return {'status':'ok','service':'KisanSetu AI','passages_loaded':len(retriever.passages),'demo_mode':config.DEMO_MODE}
@app.post('/ask',response_model=AskResponse)
def ask(req: AskRequest):
    start=time.perf_counter(); result=answer_query(req.query,req.lang,req.location)
    iid=log_interaction(req.query,_language(req.query,req.lang),result,int((time.perf_counter()-start)*1000))
    result['interaction_id']=iid
    return result
