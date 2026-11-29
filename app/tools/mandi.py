"""Agmarknet/data.gov.in price lookup. Requires a data.gov.in API key."""
from datetime import datetime
from .. import config
from .http import ToolError,get_json
RESOURCE='https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070'
def _to_iso(value):
    for fmt in ('%d/%m/%Y','%Y-%m-%d'):
        try: return datetime.strptime(value,fmt).date().isoformat()
        except (ValueError,TypeError): pass
    return value
def _num(value):
    try: return int(float(value))
    except (TypeError,ValueError): return None
def parse_records(payload,commodity,market):
    best=None
    for rec in (payload or {}).get('records',[]):
        modal,lo,hi=(_num(rec.get(k)) for k in ('modal_price','min_price','max_price'))
        if modal is None: continue
        cand={'market':rec.get('market') or market,'commodity':rec.get('commodity') or commodity,'state':rec.get('state'),'date':_to_iso(rec.get('arrival_date','')),'min':lo,'max':hi,'modal':modal,'unit':'Rs per quintal','source':'Agmarknet via data.gov.in','sample':False}
        if best is None or cand['date']>best['date']: best=cand
    return best
def fetch_price(commodity_api_name,market):
    if config.DEMO_MODE and not config.MANDI_API_KEY:
        return {'market':market,'commodity':commodity_api_name,'state':None,'date':datetime.now().date().isoformat(),'min':1450,'max':1900,'modal':1700,'unit':'Rs per quintal','source':'Sample data for demonstration','sample':True}
    if not config.MANDI_API_KEY: raise ToolError('MANDI_API_KEY not set')
    base={'api-key':config.MANDI_API_KEY,'format':'json','limit':100,'filters[commodity]':commodity_api_name}
    for field in ('market','district'):
        try: payload=get_json(RESOURCE,{**base,f'filters[{field}]':market},ttl=3600,timeout=10)
        except Exception as exc: raise ToolError('mandi service unavailable') from exc
        result=parse_records(payload,commodity_api_name,market)
        if result: return result
    return None
