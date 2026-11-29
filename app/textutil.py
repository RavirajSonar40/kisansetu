"""Small multilingual tokenisation helpers for the lexical prototype."""
import re, unicodedata
STOP={'the','is','a','an','in','on','for','to','of','and','my','me','what','how','when','about','का','की','के','में','है','हैं','को','और','मुझे','मेरा','मेरी','क्या','कब','कसे','आहे','माझ्या','मला'}
def normalize(text):
    text=unicodedata.normalize('NFKC',str(text)).lower()
    return re.sub(r'\s+',' ',text).strip()
def tokenize(text):
    tokens=[]; current=[]
    for ch in normalize(text):
        if unicodedata.category(ch)[0] in ('L','M','N') or ch=='_': current.append(ch)
        elif current:
            tokens.append(''.join(current)); current=[]
    if current: tokens.append(''.join(current))
    return tokens
def informative_tokens(text):
    return [t for t in tokenize(text) if len(t)>1 and t not in STOP]
def with_prefixes(tokens):
    out=[]
    for t in tokens:
        out.append(t)
        if len(t)>=5: out.append('~'+t[:4])
    return out
