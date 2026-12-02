"""Bounded static HTML inspection. No scripts, cookies, form submissions or proxies."""
import http.client, socket, ssl, ipaddress, re
from html.parser import HTMLParser
from urllib.parse import urlsplit, urljoin

BRANDS = {'facebook': ('facebook.com', 'fb.com'), 'paypal': ('paypal.com',), 'microsoft': ('microsoft.com','live.com','microsoftonline.com'), 'google': ('google.com',), 'apple': ('apple.com',)}
def belongs(host, domains):
    return any(host == d or host.endswith('.'+d) for d in domains)

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.password = False; self.actions = []; self.text = []; self.hidden = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('script','style'): self.hidden += 1
        if tag == 'input' and (a.get('type') or '').lower() == 'password': self.password = True
        if tag == 'form': self.actions.append(a.get('action') or '')
    def handle_endtag(self, tag):
        if tag in ('script','style'): self.hidden = max(0,self.hidden-1)
    def handle_data(self, data):
        if not self.hidden: self.text.append(data)

def inspect_html(html, url):
    p = Page(); p.feed(html); host = urlsplit(url).hostname or ''; points = 0; reasons = []
    if p.password:
        reasons.append('Nội dung HTML có ô nhập mật khẩu (không tự nó chứng minh lừa đảo).')
        text = ' '.join(p.text).lower()
        for brand, domains in BRANDS.items():
            if re.search(r'\b'+brand+r'\b', text) and not belongs(host, domains):
                points += 60; reasons.append(f'Biểu mẫu mật khẩu nhắc đến {brand} trên tên miền ngoài danh sách chính thức đã biết; nghi giả mạo.'); break
        for action in p.actions:
            dest = urlsplit(urljoin(url,action))
            if dest.scheme not in ('http','https') or dest.hostname != host:
                points += 25; reasons.append('Biểu mẫu có đích gửi khác host hoặc giao thức bất thường.'); break
    return points, reasons

def public_ip(host, port):
    addresses = socket.getaddrinfo(host,port,type=socket.SOCK_STREAM)
    ips = [ipaddress.ip_address(a[4][0]) for a in addresses]
    if not ips or any(not ip.is_global or ip.is_multicast or ip.is_reserved or getattr(ip,'ipv4_mapped',None) for ip in ips):
        raise ValueError('Địa chỉ không phải IP công cộng được phép')
    return str(ips[0])

class PinnedHTTPS(http.client.HTTPSConnection):
    def __init__(self, host, ip, port):
        super().__init__(host,port,timeout=4,context=ssl.create_default_context()); self.ip=ip
    def connect(self):
        sock=socket.create_connection((self.ip,self.port),self.timeout)
        try: self.sock=self._context.wrap_socket(sock,server_hostname=self.host)
        except Exception: sock.close(); raise

def fetch_page(url):
    for _ in range(4):
        u=urlsplit(url); host=u.hostname or ''; port=u.port or (443 if u.scheme=='https' else 80)
        if u.scheme not in ('http','https') or u.username is not None or u.password is not None or port != (443 if u.scheme=='https' else 80) or not host or '\\' in url or any(ord(c)<33 for c in url):
            raise ValueError('URL không đáp ứng chính sách truy cập')
        ip=public_ip(host,port)
        conn=PinnedHTTPS(host,ip,port) if u.scheme=='https' else http.client.HTTPConnection(ip,port,timeout=4)
        try:
            conn.request('GET',u.path or '/',headers={'Host':host,'User-Agent':'ScamGuard-Static-Scanner/1.0','Accept':'text/html','Accept-Encoding':'identity','Connection':'close'})
            r=conn.getresponse()
            if r.status in (301,302,303,307,308):
                url=urljoin(url,r.getheader('Location') or ''); continue
            if r.status != 200 or 'text/html' not in (r.getheader('Content-Type') or '').lower() or r.getheader('Content-Encoding','identity').lower()!='identity': raise ValueError('Không có HTML phù hợp')
            data=r.read(262145)
            if len(data)>262144: raise ValueError('HTML vượt giới hạn')
            return url,data.decode('utf-8',errors='replace')
        finally: conn.close()
    raise ValueError('Quá nhiều chuyển hướng')
