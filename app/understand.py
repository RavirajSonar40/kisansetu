"""Transparent rule-based intent and crop detection for English, Hindi and Marathi."""
import json
from dataclasses import dataclass,field
from . import config
from .textutil import normalize,tokenize
CROPS=json.loads((config.DATA_DIR/'crops.json').read_text(encoding='utf-8'))
WEATHER_WORDS=['weather','rain','forecast','temperature','humidity','mausam','barish','baarish','मौसम','बारिश','बरसात','तापमान','हवामान','पाऊस']
PRICE_WORDS=['price','rate','mandi','bhav','bhaav','market','sell','भाव','दाम','कीमत','मंडी','बाजार','दर','किंमत']
SCHEME_WORDS=['scheme','yojana','subsidy','loan','insurance','kcc','pmfby','kusum','pm-kisan','pmkisan','योजना','अनुदान','सब्सिडी','कर्ज','ऋण','बीमा','विमा','पीएम','कुसुम']
CROPISH_WORDS=['pest','disease','insect','irrigation','water','fertilizer','fertiliser','urea','leaf','leaves','yellow','sowing','harvest','keet','khad','sinchai','कीट','रोग','सिंचाई','पानी','खाद','उर्वरक','पत्ती','पत्तियाँ','पीली','बुवाई','कटाई','कीड','पाणी','खत','पाने','पिवळी','फसल','पीक','फवारणी']
DOSE_WORDS=['dose','dosage','quantity','how much','per acre','per hectare','ml','gram','grams','litre','liter','mixing','mix','ratio','concentration','kg','मात्रा','डोज','डोस','कितना','कितनी','प्रति एकड़','ग्राम','मिली','लीटर','किलो','प्रमाण','किती','एकरी','प्रति एकर','एकर']
CHEMICAL_WORDS=['pesticide','insecticide','fungicide','herbicide','weedicide','chemical','spray','poison','medicine','imidacloprid','chlorpyrifos','glyphosate','mancozeb','urea','dap','fertilizer','fertiliser','npk','कीटनाशक','दवा','दवाई','छिड़काव','स्प्रे','रसायन','फफूंदनाशी','यूरिया','डीएपी','खाद','उर्वरक','कीटकनाशक','औषध','फवारणी','युरिया','खत']
def _has(tokens,words):
    norm=[normalize(w) for w in words]; count=0
    for tok in tokens:
        if any(' ' not in w and '-' not in w and (tok==w or (len(w)>=3 and tok.startswith(w))) for w in norm): count+=1
    return count
def _phrase_hits(text,words):
    text=normalize(text)
    return sum(1 for w in words if (' ' in w or '-' in w) and normalize(w) in text)
def detect_crop(tokens):
    for crop,info in CROPS.items():
        for alias in info['aliases']:
            a=normalize(alias.lstrip('='))
            if a in tokens or ('=' not in alias and len(a)>=3 and any(t.startswith(a) for t in tokens)): return crop
    joined=' '.join(tokens)
    for crop,info in CROPS.items():
        for alias in info['aliases']:
            a=normalize(alias.lstrip('='))
            if ' ' in a and a in joined: return crop
    return None
@dataclass
class Understanding:
    intent:str
    crop:str|None=None
    dosage_query:bool=False
    tokens:list[str]=field(default_factory=list)
def understand(text):
    tokens=tokenize(text)
    scores={'price':_has(tokens,PRICE_WORDS)+_phrase_hits(text,PRICE_WORDS),'weather':_has(tokens,WEATHER_WORDS)+_phrase_hits(text,WEATHER_WORDS),'scheme':_has(tokens,SCHEME_WORDS)+_phrase_hits(text,SCHEME_WORDS)}
    crop=detect_crop(tokens)
    dose=bool(_has(tokens,DOSE_WORDS)+_phrase_hits(text,DOSE_WORDS)) and bool(_has(tokens,CHEMICAL_WORDS)+_phrase_hits(text,CHEMICAL_WORDS))
    best=max(scores,key=scores.get)
    if scores[best]>0:
        top=max(scores.values()); intent=next((x for x in ('price','weather','scheme') if scores[x]==top),best)
    elif crop or _has(tokens,CROPISH_WORDS): intent='crop'
    else: intent='other'
    return Understanding(intent,crop,dose,tokens)
def crop_tokens(tokens):
    return {t for t in tokens if detect_crop([t]) is not None}
