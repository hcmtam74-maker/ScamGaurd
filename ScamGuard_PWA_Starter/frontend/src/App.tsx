import { useEffect, useMemo, useState } from 'react'
import {
  ShieldCheck, LayoutDashboard, MessageSquareText, Link2, History,
  Settings, Search, ArrowUpRight, AlertTriangle, CheckCircle2,
  Clock3, Trash2, ShieldAlert, Menu, X, ChevronRight, LockKeyhole,
  Activity, Globe2, Sparkles
} from 'lucide-react'

type ScanKind = 'SMS' | 'URL'
type Result = {
  id?: number; kind: ScanKind; level: 'LOW' | 'REVIEW' | 'HIGH' | 'INVALID'
  score: number; reasons: string[]; advice: string; created_at?: string
}
type HistoryItem = Result & { id: number; created_at: string }
const API = `http://${window.location.hostname}:8000`

function App() {
  const [page, setPage] = useState('overview')
  const [kind, setKind] = useState<ScanKind>('SMS')
  const [text, setText] = useState('')
  const [result, setResult] = useState<Result | null>(null)
  const [history, setHistory] = useState<HistoryItem[]>([])
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [mobileNav, setMobileNav] = useState(false)
  const [apiOnline, setApiOnline] = useState(false)
  const [token, setToken] = useState<string>(() => localStorage.getItem('scamguard_token') || '')
  const [userEmail, setUserEmail] = useState('')
  const [authMode, setAuthMode] = useState<'login'|'register'>('login')
  const [showAuth, setShowAuth] = useState(false)
  const [authBusy, setAuthBusy] = useState(false)
  const [authError, setAuthError] = useState('')

  const authHeaders = () => token ? { Authorization: `Bearer ${token}` } : {}

  useEffect(() => {
    if (!token) return
    fetch(`${API}/api/auth/me`, { headers: authHeaders() })
      .then(async r => { if (!r.ok) throw new Error('Phiên đăng nhập hết hạn'); return r.json() })
      .then(u => setUserEmail(u.email))
      .catch(() => { localStorage.removeItem('scamguard_token'); setToken(''); setUserEmail('') })
  }, [])

  async function submitAuth(email: string, password: string) {
    setAuthBusy(true); setAuthError('')
    try {
      const endpoint = authMode === 'login' ? 'login' : 'register'
      const res = await fetch(`${API}/api/auth/${endpoint}`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password })
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Không thể xác thực tài khoản.')
      localStorage.setItem('scamguard_token', data.access_token)
      setToken(data.access_token); setUserEmail(data.user.email)
    } catch (e) { setAuthError(e instanceof Error ? e.message : 'Có lỗi xảy ra.') }
    finally { setAuthBusy(false) }
  }

  function logout() {
    localStorage.removeItem('scamguard_token'); setToken(''); setUserEmail('')
    setHistory([]); setResult(null); setPage('overview')
  }

  async function loadHistory() {
    try {
      const res = await fetch(`${API}/api/history`, { headers: authHeaders() })
      if (!res.ok) throw new Error('API unavailable')
      setHistory(await res.json())
      setApiOnline(true)
    } catch {
      setApiOnline(false)
    }
  }
  useEffect(() => { if (token) loadHistory() }, [token])

  const highCount = history.filter(x => x.level === 'HIGH').length
  const reviewCount = history.filter(x => x.level === 'REVIEW').length

  async function runScan() {
    if (!text.trim()) return
    setBusy(true); setError(''); setResult(null)
    try {
      const res = await fetch(`${API}/api/scan`, {
        method: 'POST', headers: { 'Content-Type': 'application/json', ...authHeaders() },
        body: JSON.stringify({ kind, text: text.trim() })
      })
      if (!res.ok) throw new Error('Không thể phân tích. Hãy kiểm tra Backend.')
      const data: Result = await res.json()
      setResult(data); await loadHistory()
    } catch {
      setError('Không kết nối được ScamGuard Engine. Hãy kiểm tra máy tính đang chạy Backend.')
    } finally { setBusy(false) }
  }

  async function clearHistory() {
    if (!confirm('Bạn có chắc muốn xóa toàn bộ lịch sử kiểm tra?')) return
    await fetch(`${API}/api/history`, { method: 'DELETE', headers: authHeaders() })
    setHistory([]); setPage('history')
  }

  const nav = [
    { id: 'overview', label: 'Tổng quan', icon: LayoutDashboard },
    { id: 'scanner', label: 'Kiểm tra nội dung', icon: MessageSquareText },
    { id: 'history', label: 'Lịch sử cảnh báo', icon: History },
    { id: 'settings', label: 'Quyền riêng tư', icon: Settings },
  ]
  const title = nav.find(n => n.id === page)?.label ?? 'Tổng quan'

  if (!token && !showAuth) return <WelcomeScreen onStart={() => { setAuthMode('login'); setShowAuth(true) }} />
  if (!token) return <AuthScreen mode={authMode} setMode={setAuthMode} busy={authBusy} error={authError} onSubmit={submitAuth}/>

  return <div className="app-shell">
    <aside className={`sidebar ${mobileNav ? 'open' : ''}`}>
      <div className="brand">
        <div className="brand-mark"><ShieldCheck size={24}/></div>
        <div><strong>ScamGuard</strong><span>PREMIUM SECURITY</span></div>
        <button className="close-nav" onClick={() => setMobileNav(false)}><X/></button>
      </div>
      <div className="workspace-label">WORKSPACE</div>
      <nav>
        {nav.map(item => <button key={item.id} className={`nav-item ${page === item.id ? 'active' : ''}`}
          onClick={() => { setPage(item.id); setMobileNav(false) }}>
          <item.icon size={18}/><span>{item.label}</span>{page === item.id && <ChevronRight size={15} className="nav-chevron"/>}
        </button>)}
      </nav>
      <div className="sidebar-bottom">
        <div className="privacy-mini"><LockKeyhole size={17}/><div><b>Phân tích riêng tư</b><span>Dữ liệu lưu trên máy của bạn</span></div></div>
        <div className="profile"><div className="avatar">SG</div><div><b>{userEmail || 'ScamGuard User'}</b><span>Tài khoản cá nhân</span></div><button className="logout-mini" onClick={logout} title="Đăng xuất">↗</button></div>
      </div>
    </aside>

    {mobileNav && <button className="scrim" onClick={() => setMobileNav(false)} aria-label="Đóng menu"/>}

    <main className="main-area">
      <header className="topbar">
        <button className="mobile-menu" onClick={() => setMobileNav(true)}><Menu/></button>
        <div className="crumb">Workspace <ChevronRight size={14}/> <b>{title}</b></div>
        <div className="top-status"><span className={`status-dot ${apiOnline ? 'ok' : ''}`}/>{apiOnline ? 'Engine đang hoạt động' : 'Đang kết nối Engine'}</div>
      </header>

      <div className="content">
        {page === 'overview' && <>
          <div className="welcome-row">
            <div><div className="eyebrow"><Sparkles size={14}/> DIGITAL SAFETY CENTER</div>
              <h1>Bảo vệ bạn trước <span>lừa đảo trực tuyến.</span></h1>
              <p>Kiểm tra tin nhắn và đường link đáng ngờ trước khi tương tác.</p></div>
            <button className="primary-btn" onClick={() => setPage('scanner')}><Search size={17}/> Kiểm tra ngay</button>
          </div>
          <div className="hero-card">
            <div className="hero-copy"><div className="hero-tag"><ShieldCheck size={15}/> SCAMGUARD PROTECTION</div>
              <h2>An toàn bắt đầu từ<br/>một lần kiểm tra.</h2>
              <p>Phát hiện dấu hiệu bất thường trong nội dung tin nhắn và địa chỉ website bằng bộ quy tắc phân tích ScamGuard.</p>
              <button className="hero-btn" onClick={() => setPage('scanner')}>Bắt đầu kiểm tra <ArrowUpRight size={16}/></button>
            </div>
            <div className="hero-art"><div className="orbit orbit-one"/><div className="orbit orbit-two"/><div className="shield-big"><ShieldCheck size={76}/></div><div className="floating-chip chip-a"><CheckCircle2 size={16}/> Privacy first</div><div className="floating-chip chip-b"><Activity size={16}/> Risk analysis</div></div>
          </div>
          <div className="section-heading"><div><h3>Tổng quan hoạt động</h3><p>Thống kê từ lịch sử kiểm tra trên thiết bị này</p></div><span className="period-pill"><Clock3 size={14}/> Tất cả thời gian</span></div>
          <div className="stats-grid">
            <Stat icon={<Activity/>} label="Tổng lượt kiểm tra" value={history.length} tone="blue"/>
            <Stat icon={<ShieldAlert/>} label="Cảnh báo nguy cơ cao" value={highCount} tone="red"/>
            <Stat icon={<AlertTriangle/>} label="Cần xem xét" value={reviewCount} tone="amber"/>
          </div>
          <div className="bottom-grid">
            <div className="panel recent-panel"><div className="panel-head"><div><h3>Kiểm tra gần đây</h3><p>Các hoạt động mới nhất</p></div><button className="text-btn" onClick={() => setPage('history')}>Xem tất cả <ArrowUpRight size={14}/></button></div>
              {history.length ? history.slice(0,4).map(item => <HistoryRow key={item.id} item={item}/>) : <Empty text="Chưa có hoạt động nào. Hãy thực hiện lần kiểm tra đầu tiên."/>}
            </div>
            <div className="panel tips-panel"><div className="tips-icon"><LockKeyhole/></div><h3>Nguyên tắc an toàn</h3><p>ScamGuard chỉ đánh giá dấu hiệu dựa trên quy tắc cơ bản. Kết quả LOW không đồng nghĩa nội dung chắc chắn an toàn.</p><div className="tip-line"><CheckCircle2/> Không chia sẻ OTP hoặc mật khẩu.</div><div className="tip-line"><CheckCircle2/> Xác minh qua kênh chính thức.</div></div>
          </div>
        </>}

        {page === 'scanner' && <div className="page-wrap">
          <div className="page-intro"><div className="eyebrow"><ShieldCheck size={14}/> SCAM DETECTION ENGINE</div><h1>Kiểm tra an toàn</h1><p>Phân tích nội dung đáng ngờ với bộ quy tắc ScamGuard.</p></div>
          <div className="scanner-layout">
            <section className="panel scan-panel">
              <div className="tab-switch"><button className={kind === 'SMS' ? 'selected' : ''} onClick={() => {setKind('SMS');setResult(null)}}><MessageSquareText size={17}/> Tin nhắn SMS</button><button className={kind === 'URL' ? 'selected' : ''} onClick={() => {setKind('URL');setResult(null)}}><Link2 size={17}/> Đường link URL</button></div>
              <label className="field-label">{kind === 'SMS' ? 'NỘI DUNG TIN NHẮN' : 'ĐỊA CHỈ WEBSITE'}</label>
              <textarea value={text} onChange={e => {setText(e.target.value);setResult(null)}} placeholder={kind === 'SMS' ? 'Dán nội dung tin nhắn bạn muốn kiểm tra...' : 'Ví dụ: https://example.com'} rows={7}/>
              <div className="field-foot"><span>{text.length.toLocaleString('vi-VN')} ký tự</span><button onClick={() => {setText('');setResult(null)}}>Xóa nội dung</button></div>
              <button className="primary-btn scan-submit" disabled={!text.trim() || busy} onClick={runScan}>{busy ? <span className="spinner"/> : <Search size={17}/>} {busy ? 'Đang phân tích...' : 'Phân tích rủi ro'}</button>
              {error && <div className="error-box"><AlertTriangle size={17}/>{error}</div>}
              <div className="privacy-note"><LockKeyhole size={16}/><span>Nội dung chỉ được xử lý để phân tích và không được lưu vào lịch sử.</span></div>
            </section>
            <section className="result-column">
              {result ? <ResultCard result={result}/> : <div className="panel result-placeholder"><div className="result-orb"><ShieldCheck size={42}/></div><h3>Kết quả phân tích</h3><p>Kết quả và khuyến nghị sẽ xuất hiện tại đây sau khi bạn thực hiện kiểm tra.</p><div className="result-steps"><span><i>1</i> Nhập nội dung</span><span><i>2</i> Phân tích quy tắc</span><span><i>3</i> Xem khuyến nghị</span></div></div>}
              <div className="disclaimer"><AlertTriangle size={16}/><span>ScamGuard là công cụ hỗ trợ nhận diện dấu hiệu rủi ro, không thay thế xác minh từ ngân hàng, cơ quan chức năng hoặc nhà cung cấp dịch vụ.</span></div>
            </section>
          </div>
        </div>}

        {page === 'history' && <div className="page-wrap"><div className="page-intro"><div className="eyebrow"><History size={14}/> ACTIVITY LOG</div><h1>Lịch sử cảnh báo</h1><p>Theo dõi những lần kiểm tra đã thực hiện.</p></div><div className="panel history-panel"><div className="panel-head"><div><h3>Hoạt động gần đây</h3><p>{history.length} lượt kiểm tra được ghi nhận</p></div><button className="danger-ghost" onClick={clearHistory} disabled={!history.length}><Trash2 size={15}/> Xóa lịch sử</button></div>{history.length ? history.map(item => <HistoryRow key={item.id} item={item} detailed/>) : <Empty text="Lịch sử đang trống. Các lượt kiểm tra sẽ xuất hiện tại đây."/>}</div></div>}

        {page === 'settings' && <div className="page-wrap"><div className="page-intro"><div className="eyebrow"><LockKeyhole size={14}/> PRIVACY CENTER</div><h1>Quyền riêng tư</h1><p>Thông tin về cách ScamGuard xử lý dữ liệu trong bản thử nghiệm.</p></div><div className="panel settings-card"><div className="setting-row"><div className="setting-icon"><LockKeyhole/></div><div><b>Lưu nội dung gốc</b><p>ScamGuard không lưu nội dung SMS hoặc URL gốc vào lịch sử.</p></div><span className="setting-state">ĐÃ TẮT</span></div><div className="setting-row"><div className="setting-icon"><History/></div><div><b>Lưu lịch sử kết quả</b><p>Chỉ lưu loại kiểm tra, mức độ, điểm, lý do và thời gian trên máy đang chạy Backend.</p></div><span className="setting-state on">ĐANG BẬT</span></div><div className="setting-row"><div className="setting-icon"><Globe2/></div><div><b>Phân tích ngoại tuyến</b><p>Bộ quy tắc hiện tại chạy trên Backend cục bộ; không tra cứu danh tiếng website trên Internet.</p></div><span className="setting-state on">LOCAL</span></div></div></div>}
      </div>
      <footer className="footer"><span>© 2026 ScamGuard</span><span><ShieldCheck size={14}/> Premium Security · Bản thử nghiệm</span></footer>
    </main>
  </div>
}

function WelcomeScreen({onStart}:{onStart:()=>void}) {
  return <main className="welcome-screen">
    <div className="welcome-screen-content">
      <div className="welcome-screen-brand">
        <img src="/scamguard-welcome.png" alt="ScamGuard" />
      </div>
      <h1>Giúp bạn nhận biết và<br/><span>tránh lừa đảo trên Internet</span></h1>
      <p>Kiểm tra tin nhắn và đường link đáng ngờ, cảnh báo rủi ro nhanh chóng,<br className="desktop-break"/> giúp bạn an tâm hơn khi sử dụng Internet.</p>
      <button className="welcome-start" onClick={onStart}>
        <ShieldCheck size={24}/> Bắt đầu ngay <ArrowUpRight size={25}/>
      </button>
    </div>
  </main>
}

function AuthScreen({mode,setMode,busy,error,onSubmit}:{mode:'login'|'register',setMode:(m:'login'|'register')=>void,busy:boolean,error:string,onSubmit:(email:string,password:string)=>void}) {
  const [email,setEmail]=useState('')
  const [password,setPassword]=useState('')
  return <div className="auth-shell">
    <div className="auth-card">
      <div className="auth-brand"><div className="brand-mark"><ShieldCheck size={27}/></div><div><b>ScamGuard</b><span>PREMIUM SECURITY</span></div></div>
      <div className="auth-eyebrow"><LockKeyhole size={14}/> DIGITAL PROTECTION</div>
      <h1>{mode==='login'?'Chào mừng trở lại':'Tạo tài khoản ScamGuard'}</h1>
      <p className="auth-sub">{mode==='login'?'Đăng nhập để truy cập không gian bảo vệ cá nhân.':'Đăng ký để lưu lịch sử kiểm tra riêng cho tài khoản của bạn.'}</p>
      <form onSubmit={e=>{e.preventDefault();onSubmit(email,password)}} className="auth-form">
        <label>Email</label><input type="email" autoComplete="email" required value={email} onChange={e=>setEmail(e.target.value)} placeholder="name@example.com"/>
        <label>Mật khẩu</label><input type="password" autoComplete={mode==='login'?'current-password':'new-password'} required minLength={8} value={password} onChange={e=>setPassword(e.target.value)} placeholder="Ít nhất 8 ký tự"/>
        {mode==='register'&&<small>Mật khẩu cần tối thiểu 8 ký tự.</small>}
        {error&&<div className="auth-error">{error}</div>}
        <button className="primary-btn auth-submit" disabled={busy}>{busy?'Đang xử lý...':mode==='login'?'Đăng nhập':'Tạo tài khoản'}</button>
      </form>
      <div className="auth-switch">{mode==='login'?'Chưa có tài khoản?':'Đã có tài khoản?'} <button onClick={()=>{setMode(mode==='login'?'register':'login')}}>{mode==='login'?'Đăng ký ngay':'Đăng nhập'}</button></div>
      <div className="auth-safe"><LockKeyhole size={14}/> Mật khẩu được băm trước khi lưu. Không lưu mật khẩu dạng văn bản.</div>
    </div>
  </div>
}

function Stat({icon,label,value,tone}:{icon:React.ReactNode,label:string,value:number,tone:string}) {
  return <div className="stat-card"><div className={`stat-icon ${tone}`}>{icon}</div><div><span>{label}</span><strong>{value}</strong></div><div className="stat-spark">↗</div></div>
}
function HistoryRow({item,detailed=false}:{item:HistoryItem,detailed?:boolean}) {
  const cls = item.level.toLowerCase()
  return <div className={`history-row ${detailed?'detailed':''}`}><div className={`history-kind ${item.kind.toLowerCase()}`}>{item.kind === 'SMS' ? <MessageSquareText/> : <Link2/>}</div><div className="history-main"><b>{item.kind === 'SMS' ? 'Phân tích tin nhắn' : 'Kiểm tra đường link'}</b><span>{new Date(item.created_at).toLocaleString('vi-VN')}</span>{detailed && <small>{item.reasons.join(' · ')}</small>}</div><div className={`risk-pill ${cls}`}>{item.level === 'HIGH' ? 'Nguy cơ cao' : item.level === 'REVIEW' ? 'Cần xem xét' : item.level === 'INVALID' ? 'Không hợp lệ' : 'Thấp'}</div><div className="score">{item.score}<small>/100</small></div></div>
}
function ResultCard({result}:{result:Result}) {
  const cls = result.level.toLowerCase()
  const label = result.level === 'HIGH' ? 'Nguy cơ cao' : result.level === 'REVIEW' ? 'Cần xem xét' : result.level === 'INVALID' ? 'Không hợp lệ' : 'Chưa thấy dấu hiệu rõ'
  return <div className={`panel result-card ${cls}`}><div className="result-card-top"><span>KẾT QUẢ PHÂN TÍCH</span><span className={`risk-pill ${cls}`}>{label}</span></div><div className="score-display"><strong>{result.score}</strong><span>/100</span></div><div className="meter"><i style={{width:`${result.score}%`}}/></div><h3>Dấu hiệu được phát hiện</h3><ul>{result.reasons.map((r,i)=><li key={i}><AlertTriangle size={15}/>{r}</li>)}</ul><div className="advice"><ShieldCheck size={19}/><div><b>Khuyến nghị ScamGuard</b><p>{result.advice}</p></div></div></div>
}
function Empty({text}:{text:string}) { return <div className="empty"><div><ShieldCheck size={26}/></div><p>{text}</p></div> }

export default App
