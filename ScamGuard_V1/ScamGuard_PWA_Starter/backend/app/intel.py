"""Optional external lookups. No keys embedded; no negative result means safe."""
import os, json, http.client
from datetime import datetime, timezone
from urllib.parse import quote, urlsplit

def request(host, path, payload=None):
    c = http.client.HTTPSConnection(host, timeout=4)
    try:
        c.request('POST' if payload is not None else 'GET', path, body=json.dumps(payload) if payload is not None else None, headers={'Content-Type':'application/json','Accept':'application/json'})
        r=c.getresponse(); data=r.read(524289)
        if r.status != 200 or len(data)>524288: raise ValueError('Lookup unavailable')
        return json.loads(data)
    finally: c.close()

def reputation(url):
    key=os.getenv('SCAMGUARD_GSB_KEY')
    if not key: return 0, 'Safe Browsing chưa cấu hình API key.'
    try:
        data=request('safebrowsing.googleapis.com','/v4/threatMatches:find?key='+quote(key,safe=''),{'client':{'clientId':'scamguard','clientVersion':'2.0'},'threatInfo':{'threatTypes':['MALWARE','SOCIAL_ENGINEERING','UNWANTED_SOFTWARE','POTENTIALLY_HARMFUL_APPLICATION'],'platformTypes':['ANY_PLATFORM'],'threatEntryTypes':['URL'],'threatEntries':[{'url':url}]}})
        if data.get('matches'): return 100,'Google Safe Browsing ghi nhận mối đe dọa.'
        return 0,'Safe Browsing không trả về kết quả khớp; không bảo đảm an toàn.'
    except Exception: return 0,'Không tra cứu được Safe Browsing.'

def domain_age(url):
    if os.getenv('SCAMGUARD_RDAP')!='1': return 0,'RDAP chưa bật.'
    # Explicit registry endpoints, no arbitrary redirect or guessed public suffix.
    registries={'com':'rdap.verisign.com','net':'rdap.verisign.com'}
    host=(urlsplit(url).hostname or '').lower().rstrip('.'); labels=host.split('.')
    if len(labels)<2 or labels[-1] not in registries: return 0,'RDAP chưa hỗ trợ đuôi tên miền này.'
    domain='.'.join(labels[-2:]); tld=labels[-1]
    try:
        data=request(registries[tld],'/'+tld+'/v1/domain/'+quote(domain,safe=''))
        dates=[datetime.fromisoformat(e['eventDate'].replace('Z','+00:00')) for e in data.get('events',[]) if e.get('eventAction')=='registration']
        if not dates: raise ValueError()
        days=(datetime.now(timezone.utc)-min(dates)).days
        if days<0: raise ValueError()
        return (20 if days<30 else 10 if days<90 else 0),f'RDAP: tên miền đăng ký khoảng {days} ngày trước.'
    except Exception: return 0,'Không lấy được ngày đăng ký RDAP.'
