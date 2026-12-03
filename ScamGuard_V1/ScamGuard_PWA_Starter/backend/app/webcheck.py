"""Bounded static HTML inspection. No scripts, cookies, form submissions or proxies."""
import http.client, socket, ssl, ipaddress, re, os
from urllib.parse import quote
from html.parser import HTMLParser
from urllib.parse import urlsplit, urljoin

BRANDS = {'facebook': ('facebook.com', 'fb.com'), 'paypal': ('paypal.com',), 'microsoft': ('microsoft.com','live.com','microsoftonline.com'), 'google': ('google.com',), 'apple': ('apple.com',)}
def belongs(host, domains):
    return any(host == d or host.endswith('.'+d) for d in domains)

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.password = False; self.actions = []; self.text = []; self.hidden = 0; self.fields = []; self.scripts = []; self.in_script = False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('script','style'): self.hidden += 1
        if tag == 'script': self.in_script = True
        if tag == 'input': self.fields.append(' '.join(str(a.get(k) or '') for k in ('name','id','autocomplete','placeholder','aria-label','type')))
        if tag == 'input' and (a.get('type') or '').lower() == 'password': self.password = True
        if tag == 'form': self.actions.append(a.get('action') or '')
    def handle_endtag(self, tag):
        if tag in ('script','style'): self.hidden = max(0,self.hidden-1)
        if tag == 'script': self.in_script = False
    def handle_data(self, data):
        if not self.hidden: self.text.append(data)
        if self.in_script: self.scripts.append(data)

def inspect_html(html, url):
    p = Page(); p.feed(html); host = urlsplit(url).hostname or ''; points = 0; reasons = []
    fields = ' '.join(p.fields).lower()
    otp = bool(re.search(r'\b(otp|one-time-code|verification[_ -]?code|pin|mã xác minh)\b', fields))
    card = bool(re.search(r'cc-number|cc-csc|card[_ -]?number|\bcvv\b|\bcvc\b|số thẻ', fields))
    sensitive = p.password or otp or card
    if p.password: reasons.append('Có ô mật khẩu; không tự chứng minh lừa đảo.')
    if otp: points += 15; reasons.append('Có trường OTP/PIN/mã xác minh.')
    if card: points += 15; reasons.append('Có trường thông tin thẻ ngân hàng.')
    if sensitive:
        text = ' '.join(p.text).lower()
        for brand, domains in BRANDS.items():
            if re.search(r'\b'+brand+r'\b', text) and not belongs(host, domains):
                points += 60; reasons.append(f'Thông tin nhạy cảm và thương hiệu {brand} ngoài tên miền đã biết; nghi giả mạo.'); break
        if re.search(r'urgent|suspended|verify immediately|khẩn cấp|khóa tài khoản|ngay lập tức',text):
            points += 25; reasons.append('Thu thập thông tin nhạy cảm kèm ngôn ngữ gây áp lực.')
        for action in p.actions:
            dest = urlsplit(urljoin(url,action))
            if dest.scheme != 'https' or dest.hostname != host:
                points += 25; reasons.append('Biểu mẫu có đích gửi khác host hoặc không dùng HTTPS.'); break
    scripts = ' '.join(p.scripts).lower()
    if re.search(r'createelement|innerhtml|insertadjacenthtml|document\.write', scripts) and re.search(r'password|one-time-code|\botp\b|cc-number|\bcvv\b', scripts):
        points += 25; reasons.append('JavaScript tĩnh có dấu hiệu tạo trường nhạy cảm; chưa xác minh biểu mẫu động.')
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
            target=quote(u.path or '/',safe="/%:@!$&'()*+,;=-._~")
            if os.getenv('SCAMGUARD_FULL_QUERY')=='1' and u.query: target+='?'+quote(u.query,safe="%/?@:!$&'()*+,;=-._~")
            conn.request('GET',target,headers={'Host':host,'User-Agent':'ScamGuard-Static-Scanner/1.0','Accept':'text/html','Accept-Encoding':'identity','Connection':'close'})
            r=conn.getresponse()
            if r.status in (301,302,303,307,308):
                url=urljoin(url,r.getheader('Location') or ''); continue
            if r.status != 200 or 'text/html' not in (r.getheader('Content-Type') or '').lower() or r.getheader('Content-Encoding','identity').lower()!='identity': raise ValueError('Không có HTML phù hợp')
            data=r.read(262145)
            if len(data)>262144: raise ValueError('HTML vượt giới hạn')
            return url,data.decode('utf-8',errors='replace')
        finally: conn.close()
    raise ValueError('Quá nhiều chuyển hướng')
