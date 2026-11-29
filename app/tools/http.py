"""Small standard-library HTTP/JSON helper with optional in-memory caching."""
import json,time,urllib.parse,urllib.request
UA='KisanSetuAI/0.1 (student project)'
_cache={}
def get_json(url,params=None,timeout=8.0,ttl=0,headers=None):
    if params: url=f"{url}?{urllib.parse.urlencode(params,safe='[]')}"
    now=time.time()
    if ttl and url in _cache and now-_cache[url][0]<ttl: return _cache[url][1]
    req=urllib.request.Request(url,headers={'User-Agent':UA,**(headers or {})})
    with urllib.request.urlopen(req,timeout=timeout) as resp: data=json.loads(resp.read().decode('utf-8'))
    if ttl: _cache[url]=(now,data)
    return data
class ToolError(Exception): """A live-data tool could not return a result."""
