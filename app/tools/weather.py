"""Weather tool using Open-Meteo geocoding and forecast endpoints."""
from .http import ToolError,get_json
GEO_URL='https://geocoding-api.open-meteo.com/v1/search'
FORECAST_URL='https://api.open-meteo.com/v1/forecast'
def parse_forecast(payload,place):
    try:
        cur=payload['current']; daily=payload['daily']; days=[]
        for i,date in enumerate(daily['time'][:3]):
            days.append({'date':date,'tmax':round(daily['temperature_2m_max'][i]),'tmin':round(daily['temperature_2m_min'][i]),'rain_mm':round(daily['precipitation_sum'][i] or 0,1)})
        return {'place':place,'temp':round(cur['temperature_2m']),'humidity':cur.get('relative_humidity_2m'),'wind_kmh':cur.get('wind_speed_10m'),'as_of':cur['time'][:10],'days':days,'source':'Open-Meteo'}
    except (KeyError,IndexError,TypeError) as exc: raise ToolError('unexpected weather response') from exc
def geocode(name):
    data=get_json(GEO_URL,{'name':name,'count':1,'language':'en','format':'json','countryCode':'IN'},ttl=86400)
    results=(data or {}).get('results') or []
    if not results: raise ToolError(f'place not found: {name}')
    r=results[0]; label=', '.join(x for x in (r.get('name'),r.get('admin1')) if x)
    return r['latitude'],r['longitude'],label
def fetch_weather(location=None,lat=None,lon=None):
    if lat is None or lon is None:
        if not location: raise ToolError('no location')
        lat,lon,place=geocode(location)
    else: place=location or f'{lat:.2f}, {lon:.2f}'
    try:
        payload=get_json(FORECAST_URL,{'latitude':lat,'longitude':lon,'timezone':'auto','forecast_days':3,'current':'temperature_2m,relative_humidity_2m,wind_speed_10m','daily':'temperature_2m_max,temperature_2m_min,precipitation_sum'},ttl=1800)
    except Exception as exc: raise ToolError('weather service unavailable') from exc
    return parse_forecast(payload,place)
