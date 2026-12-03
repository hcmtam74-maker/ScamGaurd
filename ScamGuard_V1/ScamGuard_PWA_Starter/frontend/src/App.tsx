// Nhập các React Hook để quản lý trạng thái và tác vụ phụ.
import { useEffect, useMemo, useState } from 'react'
// Nhập các biểu tượng giao diện từ thư viện lucide-react.
import {
  ShieldCheck, LayoutDashboard, MessageSquareText, Link2, History,
  Settings, Search, ArrowUpRight, AlertTriangle, CheckCircle2,
  Clock3, Trash2, ShieldAlert, Menu, X, ChevronRight, LockKeyhole,
  Activity, Globe2, Sparkles
} from 'lucide-react'

// Khai báo hai loại nội dung được hỗ trợ kiểm tra.
type ScanKind = 'SMS' | 'URL'
// Kiểu dữ liệu kết quả phân tích trả về từ Backend, gồm mức rủi ro, điểm và khuyến nghị.
type Result = {
  id?: number; kind: ScanKind; level: 'LOW' | 'REVIEW' | 'HIGH' | 'INVALID'
  reward_points?: number; score: number; reasons: string[]; advice: string; created_at?: string
}
// Bản ghi lịch sử yêu cầu có mã định danh và thời gian tạo.
type HistoryItem = Result & { id: number; created_at: string }
// Địa chỉ Backend: dùng cùng hostname với Frontend, cổng 8000.
const API = `http://${window.location.hostname}:8000`

// Component chính: quản lý trạng thái, gọi API và điều hướng giao diện.
function App() {
  // Trang hiện tại trong workspace.
  const [page, setPage] = useState('overview')
  // Loại kiểm tra đang chọn (SMS hoặc URL).
  const [kind, setKind] = useState<ScanKind>('SMS')
  // Nội dung người dùng nhập.
  const [text, setText] = useState('')
  // Kết quả phân tích gần nhất.
  const [result, setResult] = useState<Result | null>(null)
  // Danh sách lịch sử kiểm tra.
  const [history, setHistory] = useState<HistoryItem[]>([])
  // Trạng thái đang gửi yêu cầu phân tích.
  const [busy, setBusy] = useState(false)
  // Thông báo lỗi phân tích.
  const [error, setError] = useState('')
  // Trạng thái mở menu trên thiết bị di động.
  const [mobileNav, setMobileNav] = useState(false)
  // Trạng thái kết nối, cập nhật khi tải lịch sử.
  const [apiOnline, setApiOnline] = useState(false)
  // Khôi phục token đăng nhập từ localStorage.
  const [token, setToken] = useState<string>(() => localStorage.getItem('scamguard_token') || '')
  // Email của tài khoản hiện tại.
  const [userEmail, setUserEmail] = useState('')
  // Chế độ đăng nhập hoặc đăng ký.
  const [authMode, setAuthMode] = useState<'login'|'register'>('login')
  // Điều khiển chuyển từ màn hình chào mừng sang xác thực.
  const [showAuth, setShowAuth] = useState(false)
  // Trạng thái đang xử lý xác thực.
  const [authBusy, setAuthBusy] = useState(false)
  // Thông báo xác thực tài khoản.
  const [authError, setAuthError] = useState('')

  // Tạo header Bearer để gửi token tới các API yêu cầu xác thực.
  const authHeaders = (): Record<string,string> => token ? { Authorization: `Bearer ${token}` } : {}

  // Ví điểm thưởng: số dư, trạng thái điểm danh, lịch tuần và lịch sử giao dịch.
  const [wallet,setWallet] = useState<{balance:number;daily_claimed:boolean;week:{date:string;status:string}[];events:{id:number;points:number;label:string;created_at:string}[]} | null>(null)
  // Thông báo kết quả nhận hoặc đổi điểm.
  const [rewardNotice,setRewardNotice] = useState('')
  // Khóa thao tác đổi điểm khi đang gửi yêu cầu.
  const [redeemBusy,setRedeemBusy] = useState(false)
  // Tải thông tin ví từ Backend; đặt ví về null nếu yêu cầu thất bại.
  async function loadRewards() {
    try { const r=await fetch(`${API}/api/rewards`,{headers:authHeaders()}); if(!r.ok) throw new Error(); setWallet(await r.json()) } catch { setWallet(null) }
  }
  // Tải lại ví khi token thay đổi.
  useEffect(()=>{if(token) void loadRewards(); else setWallet(null)},[token])
  // Trạng thái đang nhận thưởng điểm danh.
  const [claimBusy,setClaimBusy] = useState(false)
  // Làm mới ví mỗi 60 giây khi mở trang nhận thưởng; hủy bộ đếm khi rời trang.
  useEffect(()=>{if(token && page==='rewards') { void loadRewards(); const timer=window.setInterval(()=>void loadRewards(),60000); return ()=>window.clearInterval(timer) }},[token,page])
  // Gửi yêu cầu nhận thưởng thủ công cho ngày hiện tại.
  async function claimDaily() {
    // Ngăn gửi yêu cầu khi đang xử lý, chưa có ví hoặc đã nhận hôm nay.
    if(claimBusy || !wallet || wallet.daily_claimed) return
    setClaimBusy(true); setRewardNotice('')
    try {
      // Backend xử lý điều kiện nhận thưởng và cập nhật điểm.
      const r=await fetch(`${API}/api/rewards/claim`,{method:'POST',headers:authHeaders()})
      if(!r.ok) throw new Error('Không thể nhận thưởng. Vui lòng thử lại.')
      const data=await r.json()
      // Hiển thị thông báo dựa trên kết quả Backend trả về.
      setRewardNotice(data.earned ? 'Đã nhận 50 điểm!' : 'Bạn đã nhận thưởng hôm nay.')
      await loadRewards()
    } catch(e) {setRewardNotice(String(e))} finally {setClaimBusy(false)}
  }
  // Xử lý quy đổi 1.000 điểm sang VNĐ mô phỏng.
  async function redeem() {
    if(redeemBusy || !wallet) return
    // Nếu số dư dưới ngưỡng, hiển thị cảnh báo và dừng thao tác.
    if(wallet.balance < 1000) {
      setRewardNotice('Không thể thực hiện nếu số điểm <1000')
      alert('Không thể thực hiện nếu số điểm <1000')
      return
    }
    // Yêu cầu người dùng xác nhận trước khi gửi yêu cầu đổi điểm.
    if(!confirm('Đổi 1.000 điểm thành 1.000 VNĐ mô phỏng?')) return
    setRedeemBusy(true); setRewardNotice('')
    // Gửi yêu cầu quy đổi, xử lý lỗi thiếu điểm và tải lại số dư sau khi thành công.
    try { const r=await fetch(`${API}/api/rewards/redeem`,{method:'POST',headers:{...authHeaders(),'Content-Type':'application/json'},body:JSON.stringify({points:1000})}); if(!r.ok) { const error = await r.json().catch(()=>null); if(r.status===400 && error?.detail==='Không đủ điểm.') { alert('Không thể thực hiện nếu số điểm <1000'); throw new Error('Không thể thực hiện nếu số điểm <1000') } throw new Error('Không thể quy đổi.') }; setRewardNotice('Đã đổi 1.000 VNĐ mô phỏng; không chuyển tiền thật.'); await loadRewards() } catch(e) {setRewardNotice(String(e))} finally {setRedeemBusy(false)}
  }
  // Kiểm tra phiên đăng nhập đã lưu khi component được khởi tạo.
  useEffect(() => {
    if (!token) return
    fetch(`${API}/api/auth/me`, { headers: authHeaders() })
      .then(async r => { if (!r.ok) throw new Error('Phiên đăng nhập hết hạn'); return r.json() })
      .then(u => setUserEmail(u.email))
      .catch(() => { localStorage.removeItem('scamguard_token'); setToken(''); setUserEmail('') })
  }, [])

  // Gửi thông tin đăng nhập hoặc đăng ký đến API tương ứng.
  async function submitAuth(email: string, password: string) {
    setAuthBusy(true); setAuthError('')
    try {
      // Chọn endpoint dựa trên chế độ xác thực.
      const endpoint = authMode === 'login' ? 'login' : 'register'
      const res = await fetch(`${API}/api/auth/${endpoint}`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password })
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Không thể xác thực tài khoản.')
      // Đăng ký thành công chỉ chuyển sang đăng nhập, không tự đăng nhập.
      if(authMode === 'register') { setAuthMode('login'); setAuthError('Đăng ký thành công. Vui lòng đăng nhập.'); return }
      // Lưu token và thông tin tài khoản sau khi đăng nhập thành công.
      localStorage.setItem('scamguard_token', data.access_token)
      setToken(data.access_token); setUserEmail(data.user.email)
    } catch (e) { setAuthError(e instanceof Error ? e.message : 'Có lỗi xảy ra.') }
    finally { setAuthBusy(false) }
  }

  // Đăng xuất và xóa trạng thái dữ liệu của tài khoản trên giao diện.
  function logout() {
    localStorage.removeItem('scamguard_token'); setToken(''); setUserEmail('')
    setWallet(null); setRewardNotice(''); setHistory([]); setResult(null); setPage('overview')
  }

  // Tải lịch sử kiểm tra của tài khoản và cập nhật trạng thái kết nối.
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
  // Tự tải lịch sử khi có token đăng nhập.
  useEffect(() => { if (token) loadHistory() }, [token])

  // Đếm số lượt kiểm tra có nguy cơ cao và cần xem xét.
  const highCount = history.filter(x => x.level === 'HIGH').length
  const reviewCount = history.filter(x => x.level === 'REVIEW').length

  // Gửi nội dung SMS hoặc URL tới Backend để phân tích.
  async function runScan() {
    // Không gửi yêu cầu nếu nội dung trống.
    if (!text.trim()) return
    setBusy(true); setError(''); setResult(null)
    try {
      // Gửi loại kiểm tra và nội dung đã loại bỏ khoảng trắng đầu cuối.
      const res = await fetch(`${API}/api/scan`, {
        method: 'POST', headers: { 'Content-Type': 'application/json', ...authHeaders() },
        body: JSON.stringify({ kind, text: text.trim() })
      })
      if (!res.ok) throw new Error('Không thể phân tích. Hãy kiểm tra Backend.')
      // Nhận kết quả và đồng thời cập nhật lịch sử cùng số dư điểm thưởng.
      const data: Result = await res.json()
      setResult(data); await Promise.all([loadHistory(),loadRewards()])
    } catch {
      setError('Không kết nối được ScamGuard Engine. Hãy kiểm tra máy tính đang chạy Backend.')
    } finally { setBusy(false) }
  }

  // Yêu cầu xác nhận trước khi xóa lịch sử qua API.
  async function clearHistory() {
    if (!confirm('Bạn có chắc muốn xóa toàn bộ lịch sử kiểm tra?')) return
    await fetch(`${API}/api/history`, { method: 'DELETE', headers: authHeaders() })
    setHistory([]); setPage('history')
  }

  // Danh sách các mục điều hướng và biểu tượng tương ứng.
  const nav = [
    { id: 'overview', label: 'Tổng quan', icon: LayoutDashboard },
    { id: 'scanner', label: 'Kiểm tra nội dung', icon: MessageSquareText },
    { id: 'history', label: 'Lịch sử cảnh báo', icon: History },
    { id: 'rewards', label: 'Nhận thưởng', icon: Sparkles },
    { id: 'settings', label: 'Quyền riêng tư', icon: Settings },
  ]
  // Xác định tiêu đề trang theo mục điều hướng đang chọn.
  const title = nav.find(n => n.id === page)?.label ?? 'Tổng quan'

  // Nếu chưa đăng nhập, hiển thị màn hình chào mừng hoặc biểu mẫu xác thực.
  if (!token && !showAuth) return <WelcomeScreen onStart={() => { setAuthMode('login'); setShowAuth(true) }} />
  if (!token) return <AuthScreen mode={authMode} setMode={setAuthMode} busy={authBusy} error={authError} onSubmit={submitAuth}/>

  // Bố cục chính dành cho người dùng đã đăng nhập.
  return <div className="app-shell">
    {/* Thanh điều hướng bên trái, hỗ trợ mở trên thiết bị di động. */}
    <aside className={`sidebar ${mobileNav ? 'open' : ''}`}>
      <div className="brand">
        <div className="brand-mark"><ShieldCheck size={24}/></div>
        <div><strong>ScamGuard</strong><span>PREMIUM SECURITY</span></div>
        <button className="close-nav" onClick={() => setMobileNav(false)}><X/></button>
      </div>
      <div className="workspace-label">WORKSPACE</div>
      <nav>
        {/* Tạo nút điều hướng từ danh sách nav và đánh dấu trang hiện tại. */}
        {nav.map(item => <button key={item.id} className={`nav-item ${page === item.id ? 'active' : ''}`}
          onClick={() => { setPage(item.id); setMobileNav(false) }}>
          <item.icon size={18}/><span>{item.label}</span>{page === item.id && <ChevronRight size={15} className="nav-chevron"/>}
        </button>)}
      </nav>
      {/* Thông tin quyền riêng tư, tài khoản và nút đăng xuất. */}
      <div className="sidebar-bottom">
        <div className="privacy-mini"><LockKeyhole size={17}/><div><b>Phân tích riêng tư</b><span>Dữ liệu lưu trên máy của bạn</span></div></div>
        <div className="profile"><div className="avatar">SG</div><div><b>{userEmail || 'ScamGuard User'}</b><span>Tài khoản cá nhân</span></div><button className="logout-mini" onClick={logout} title="Đăng xuất">↗</button></div>
      </div>
    </aside>

    {/* Lớp phủ giúp đóng menu trên thiết bị di động. */}
    {mobileNav && <button className="scrim" onClick={() => setMobileNav(false)} aria-label="Đóng menu"/>}

    <main className="main-area">
      {/* Header chứa đường dẫn trang, ví điểm thưởng và trạng thái tài khoản. */}
      <header className="topbar">
        <button className="mobile-menu" onClick={() => setMobileNav(true)}><Menu/></button>
        <div className="crumb">Workspace <ChevronRight size={14}/> <b>{title}</b></div>
        {/* Ví điểm thưởng mở trang nhận thưởng khi nhấn; tên tài khoản lấy phần trước @, chấm xanh dựa trên apiOnline. Hai khung có chiều cao 56px. */}
        <div style={{marginLeft:'auto',display:'flex',alignItems:'center',justifyContent:'flex-end',gap:16,flexWrap:'wrap'}}><button type="button" aria-label="Mở trang nhận thưởng" onClick={()=>setPage('rewards')} style={{display:'inline-flex',alignItems:'center',gap:9,height:56,boxSizing:'border-box',padding:'6px 14px 6px 7px',border:'1px solid #9b783d',borderRadius:999,background:'linear-gradient(135deg,#342b20,#493820)',color:'#f5d99b',cursor:'pointer',boxShadow:'0 2px 8px #00000020',whiteSpace:'nowrap',flexShrink:0}}><span aria-hidden="true" style={{display:'grid',placeItems:'center',width:32,height:32,borderRadius:'50%',background:'#c49c53',color:'#10141c'}}><Sparkles size={19}/></span><span style={{display:'flex',flexDirection:'column',textAlign:'left',lineHeight:1.15}}><span style={{fontSize:10,fontWeight:700,letterSpacing:'.05em'}}>ĐIỂM THƯỞNG</span><strong style={{fontSize:19,fontWeight:800,fontVariantNumeric:'tabular-nums'}}>{wallet ? wallet.balance.toLocaleString('vi-VN') : '—'} điểm</strong></span><ChevronRight size={16} aria-hidden="true"/></button><div className="top-status" style={{display:'inline-flex',alignItems:'center',gap:12,height:56,boxSizing:'border-box',minWidth:156,padding:'0 18px',borderRadius:999,background:'#222936',border:'1px solid #41434a',fontSize:22,fontWeight:200, color:'#fff9ef',maxWidth:240}} title={apiOnline ? "Đang kết nối hệ thống" : "Mất kết nối hệ thống"}><span className={`status-dot ${apiOnline ? 'ok' : ''}`} style={{width:11,height:11,flexShrink:0,borderRadius:'50%',background:apiOnline?'#10b981':'#94a3b8',boxShadow:apiOnline?'0 0 0 4px #10b98118':'none'}} aria-hidden="true"/><span style={{overflow:'hidden',textOverflow:'ellipsis',whiteSpace:'nowrap'}}>{userEmail.split('@')[0] || 'Tài khoản'}</span></div></div>
      </header>

      <div className="content">
        {/* Trang tổng quan: giới thiệu, thống kê và hoạt động gần đây. */}
        {page === 'overview' && <>
          <div className="welcome-row">
            <div><div className="eyebrow"><Sparkles size={14}/> DIGITAL SAFETY CENTER</div>
              <h1>Bảo vệ bạn trước <span>lừa đảo trực tuyến.</span></h1>
              <p>Kiểm tra tin nhắn và đường link đáng ngờ trước khi tương tác.</p></div>
            <button className="primary-btn" onClick={() => setPage('scanner')}><Search size={17}/> Kiểm tra ngay</button>
          </div>
          {/* Khối giới thiệu chức năng bảo vệ của ScamGuard. */}
          <div className="hero-card">
            <div className="hero-copy"><div className="hero-tag"><ShieldCheck size={15}/> SCAMGUARD PROTECTION</div>
              <h2>An toàn bắt đầu từ<br/>một lần kiểm tra.</h2>
              <p>Phát hiện dấu hiệu bất thường trong nội dung tin nhắn và địa chỉ website bằng bộ quy tắc phân tích ScamGuard.</p>
              <button className="hero-btn" onClick={() => setPage('scanner')}>Bắt đầu kiểm tra <ArrowUpRight size={16}/></button>
            </div>
            <div className="hero-art"><div className="orbit orbit-one"/><div className="orbit orbit-two"/><div className="shield-big"><ShieldCheck size={76}/></div><div className="floating-chip chip-a"><CheckCircle2 size={16}/> Privacy first</div><div className="floating-chip chip-b"><Activity size={16}/> Risk analysis</div></div>
          </div>
          <div className="section-heading"><div><h3>Tổng quan hoạt động</h3><p>Thống kê từ lịch sử kiểm tra trên thiết bị này</p></div><span className="period-pill"><Clock3 size={14}/> Tất cả thời gian</span></div>
          {/* Các thẻ thống kê được tính từ danh sách lịch sử. */}
          <div className="stats-grid">
            <Stat icon={<Activity/>} label="Tổng lượt kiểm tra" value={history.length} tone="blue"/>
            <Stat icon={<ShieldAlert/>} label="Cảnh báo nguy cơ cao" value={highCount} tone="red"/>
            <Stat icon={<AlertTriangle/>} label="Cần xem xét" value={reviewCount} tone="amber"/>
          </div>
          {/* Lịch sử gần đây và hướng dẫn an toàn. */}
          <div className="bottom-grid">
            <div className="panel recent-panel"><div className="panel-head"><div><h3>Kiểm tra gần đây</h3><p>Các hoạt động mới nhất</p></div><button className="text-btn" onClick={() => setPage('history')}>Xem tất cả <ArrowUpRight size={14}/></button></div>
              {history.length ? history.slice(0,4).map(item => <HistoryRow key={item.id} item={item}/>) : <Empty text="Chưa có hoạt động nào. Hãy thực hiện lần kiểm tra đầu tiên."/>}
            </div>
            <div className="panel tips-panel"><div className="tips-icon"><LockKeyhole/></div><h3>Nguyên tắc an toàn</h3><p>ScamGuard chỉ đánh giá dấu hiệu dựa trên quy tắc cơ bản. Kết quả LOW không đồng nghĩa nội dung chắc chắn an toàn.</p><div className="tip-line"><CheckCircle2/> Không chia sẻ OTP hoặc mật khẩu.</div><div className="tip-line"><CheckCircle2/> Xác minh qua kênh chính thức.</div></div>
          </div>
        </>}

        {/* Trang kiểm tra nội dung SMS hoặc URL. */}
        {page === 'scanner' && <div className="page-wrap">
          <div className="page-intro"><div className="eyebrow"><ShieldCheck size={14}/> SCAM DETECTION ENGINE</div><h1>Kiểm tra an toàn</h1><p>Phân tích nội dung đáng ngờ với bộ quy tắc ScamGuard.</p></div>
          <div className="scanner-layout">
            <section className="panel scan-panel">
              {/* Chuyển loại kiểm tra và xóa kết quả trước đó. */}
              <div className="tab-switch"><button className={kind === 'SMS' ? 'selected' : ''} onClick={() => {setKind('SMS');setResult(null)}}><MessageSquareText size={17}/> Tin nhắn SMS</button><button className={kind === 'URL' ? 'selected' : ''} onClick={() => {setKind('URL');setResult(null)}}><Link2 size={17}/> Đường link URL</button></div>
              <label className="field-label">{kind === 'SMS' ? 'NỘI DUNG TIN NHẮN' : 'ĐỊA CHỈ WEBSITE'}</label>
              {/* Ô nhập nội dung được liên kết với state text. */}
              <textarea value={text} onChange={e => {setText(e.target.value);setResult(null)}} placeholder={kind === 'SMS' ? 'Dán nội dung tin nhắn bạn muốn kiểm tra...' : 'Ví dụ: https://example.com'} rows={7}/>
              <div className="field-foot"><span>{text.length.toLocaleString('vi-VN')} ký tự</span><button onClick={() => {setText('');setResult(null)}}>Xóa nội dung</button></div>
              {/* Nút phân tích bị vô hiệu hóa khi nội dung trống hoặc đang xử lý. */}
              <button className="primary-btn scan-submit" disabled={!text.trim() || busy} onClick={runScan}>{busy ? <span className="spinner"/> : <Search size={17}/>} {busy ? 'Đang phân tích...' : 'Phân tích rủi ro'}</button>
              {error && <div className="error-box"><AlertTriangle size={17}/>{error}</div>}
              <div className="privacy-note"><LockKeyhole size={16}/><span>Nội dung chỉ được xử lý để phân tích và không được lưu vào lịch sử.</span></div>
            </section>
            {/* Hiển thị kết quả phân tích hoặc trạng thái chờ. */}
            <section className="result-column">
              {result ? <ResultCard result={result}/> : <div className="panel result-placeholder"><div className="result-orb"><ShieldCheck size={42}/></div><h3>Kết quả phân tích</h3><p>Kết quả và khuyến nghị sẽ xuất hiện tại đây sau khi bạn thực hiện kiểm tra.</p><div className="result-steps"><span><i>1</i> Nhập nội dung</span><span><i>2</i> Phân tích quy tắc</span><span><i>3</i> Xem khuyến nghị</span></div></div>}
              <div className="disclaimer"><AlertTriangle size={16}/><span>ScamGuard là công cụ hỗ trợ nhận diện dấu hiệu rủi ro, không thay thế xác minh từ ngân hàng, cơ quan chức năng hoặc nhà cung cấp dịch vụ.</span></div>
            </section>
          </div>
        </div>}

        {/* Trang nhận thưởng: số dư, nhận điểm thủ công, lịch 7 ngày từ Backend, tiến độ, đổi điểm và lịch sử giao dịch. */}
        {page === 'rewards' && <div className="page-wrap"><div className="page-intro"><h1>Nhận thưởng</h1></div><div className="panel settings-card"><h2>{wallet ? wallet.balance.toLocaleString('vi-VN') : '—'} điểm</h2><p>Giá trị quy đổi mô phỏng: {wallet ? wallet.balance.toLocaleString('vi-VN') : '—'} VNĐ</p><div className="setting-row" style={{padding:'20px 0',marginBottom:16,borderBottom:'1px solid #41434a'}}><div><h3>Điểm danh hằng tuần</h3><p>+50 điểm mỗi ngày</p></div><button className="primary-btn" disabled={!wallet || wallet.daily_claimed || claimBusy} onClick={claimDaily}>{claimBusy?'Đang nhận...':wallet?.daily_claimed?'Đã nhận hôm nay':'Nhận 50 điểm'}</button></div>{wallet?.week && <section style={{marginBottom:24}}><div style={{display:'flex',justifyContent:'space-between',flexWrap:'wrap',gap:8,marginBottom:12}}><strong>{wallet.week.filter(d=>d.status==='claimed').length}/7 ngày</strong><span>{wallet.week.filter(d=>d.status==='claimed').length*50}/350 điểm</span></div><div style={{display:'grid',gridTemplateColumns:'repeat(7,minmax(0,1fr))',gap:6}}>{wallet.week.map((d,i)=><div key={d.date} style={{textAlign:'center',padding:'12px 2px',borderRadius:10,border:d.status==='today'?'2px solid #e9c77d':'1px solid #41434a',background:d.status==='claimed'?'#15392b':'#222936',color:d.status==='claimed'?'#86efac':'#c9c5bb',fontSize:12}}><b>{['T2','T3','T4','T5','T6','T7','CN'][i]}</b><div>{d.date.slice(8,10)}/{d.date.slice(5,7)}</div><div style={{fontSize:20,margin:'8px 0'}}>{d.status==='claimed'?'✓':d.status==='missed'?'×':d.status==='today'?'★':'○'}</div><b>+50</b><div style={{fontSize:10,marginTop:5}}>{({claimed:'Đã nhận',missed:'Bỏ lỡ',today:'Hôm nay',future:'Chưa đến'} as Record<string,string>)[d.status]}</div></div>)}</div><progress style={{width:'100%',marginTop:12,accentColor:'#e9c77d'}} max={7} value={wallet.week.filter(d=>d.status==='claimed').length}/></section>}<button className="primary-btn" disabled={!wallet || redeemBusy} onClick={redeem}>Đổi 1.000 điểm</button><p role="status">{rewardNotice}</p><h3>Lịch sử điểm thưởng</h3>{wallet?.events.map(e=><div className="setting-row" key={e.id}><div><b>{e.label}</b><p>{new Date(e.created_at).toLocaleString('vi-VN')}</p></div><strong>{e.points>0?'+':''}{e.points} điểm</strong></div>)}</div></div>}
        {/* Trang lịch sử: hiển thị các bản ghi và nút xóa lịch sử. */}
        {page === 'history'  && <div className="page-wrap"><div className="page-intro"><div className="eyebrow"><History size={14}/> ACTIVITY LOG</div><h1>Lịch sử cảnh báo</h1><p>Theo dõi những lần kiểm tra đã thực hiện.</p></div><div className="panel history-panel"><div className="panel-head"><div><h3>Hoạt động gần đây</h3><p>{history.length} lượt kiểm tra được ghi nhận</p></div><button className="danger-ghost" onClick={clearHistory} disabled={!history.length}><Trash2 size={15}/> Xóa lịch sử</button></div>{history.length ? history.map(item => <HistoryRow key={item.id} item={item} detailed/>) : <Empty text="Lịch sử đang trống. Các lượt kiểm tra sẽ xuất hiện tại đây."/>}</div></div>}

        {/* Trang quyền riêng tư: hiển thị thông tin mô tả cách xử lý dữ liệu. */}
        {page === 'settings' && <div className="page-wrap"><div className="page-intro"><div className="eyebrow"><LockKeyhole size={14}/> PRIVACY CENTER</div><h1>Quyền riêng tư</h1><p>Thông tin về cách ScamGuard xử lý dữ liệu trong bản thử nghiệm.</p></div><div className="panel settings-card"><div className="setting-row"><div className="setting-icon"><LockKeyhole/></div><div><b>Lưu nội dung gốc</b><p>ScamGuard không lưu nội dung SMS hoặc URL gốc vào lịch sử.</p></div><span className="setting-state">ĐÃ TẮT</span></div><div className="setting-row"><div className="setting-icon"><History/></div><div><b>Lưu lịch sử kết quả</b><p>Chỉ lưu loại kiểm tra, mức độ, điểm, lý do và thời gian trên máy đang chạy Backend.</p></div><span className="setting-state on">ĐANG BẬT</span></div><div className="setting-row"><div className="setting-icon"><Globe2/></div><div><b>Phân tích ngoại tuyến</b><p>Bộ quy tắc hiện tại chạy trên Backend cục bộ; không tra cứu danh tiếng website trên Internet.</p></div><span className="setting-state on">LOCAL</span></div></div></div>}
      </div>
      {/* Chân trang ứng dụng. */}
      <footer className="footer"><span>© 2026 ScamGuard</span><span><ShieldCheck size={14}/> Premium Security · Bản thử nghiệm</span></footer>
    </main>
  </div>
}

// Màn hình chào mừng với nút chuyển đến đăng nhập.
function WelcomeScreen({onStart}:{onStart:()=>void}) {
  return <main className="welcome-screen">
    <div className="welcome-screen-content">
      <div className="welcome-screen-brand"><ShieldCheck size={34}/><strong>ScamGuard</strong></div>
      <div className="welcome-copy">
        <div className="welcome-kicker">SMART DIGITAL SECURITY</div>
        <h1>An tâm hơn trên<br/><span>không gian mạng.</span></h1>
        <p>Nhận diện tin nhắn và đường dẫn đáng ngờ.<br/>Kiểm tra trước khi tin tưởng.</p>
        <button className="welcome-start" type="button" onClick={onStart}>Bắt đầu ngay <ArrowUpRight size={21}/></button>
      </div>
      <div className="welcome-art" aria-hidden="true">
        <svg viewBox="0 0 320 320" fill="none">
          <defs><linearGradient id="royalShield" x1="75" y1="45" x2="240" y2="270" gradientUnits="userSpaceOnUse"><stop stopColor="#F5DFA8"/><stop offset=".5" stopColor="#C9A15A"/><stop offset="1" stopColor="#775621"/></linearGradient></defs>
          <circle cx="160" cy="160" r="145" stroke="#E9C77D" opacity=".18"/><circle cx="160" cy="160" r="122" stroke="#E9C77D" strokeDasharray="2 8" opacity=".4"/>
          <path d="M160 48Q204 76 250 85V160Q245 231 160 275Q75 231 70 160V85Q116 76 160 48Z" fill="#141A24" stroke="#E9C77D" strokeWidth="2"/>
          <path d="M160 64Q196 88 235 96V160Q230 219 160 258Q90 219 85 160V96Q124 88 160 64Z" fill="url(#royalShield)" stroke="#F5DFA8"/>
          <path d="M130 155L151 177L195 131" stroke="#FFF5D9" strokeWidth="12" strokeLinecap="round" strokeLinejoin="round"/>
        </svg>
      </div>
      <div className="welcome-footer">© ScamGuard <span>Security starts with awareness.</span></div>
    </div>
  </main>
}

// Biểu mẫu dùng chung cho đăng nhập và đăng ký.
function AuthScreen({mode,setMode,busy,error,onSubmit}:{mode:'login'|'register',setMode:(m:'login'|'register')=>void,busy:boolean,error:string,onSubmit:(email:string,password:string)=>void}) {
  // Quản lý email, mật khẩu, xác nhận mật khẩu và trạng thái không khớp.
  const [email,setEmail]=useState('')
  const [password,setPassword]=useState('')
  const [confirmPassword,setConfirmPassword]=useState('')
  const [mismatch,setMismatch]=useState(false)
  return <div className="auth-shell">
    <div className="auth-card">
      <div className="auth-brand"><div className="brand-mark"><ShieldCheck size={27}/></div><div><b>ScamGuard</b><span>PREMIUM SECURITY</span></div></div>
      <div className="auth-eyebrow"><LockKeyhole size={14}/> DIGITAL PROTECTION</div>
      <h1>{mode==='login'?'Chào mừng trở lại':'Tạo tài khoản ScamGuard'}</h1>
      <p className="auth-sub">{mode==='login'?'Đăng nhập để truy cập không gian bảo vệ cá nhân.':'Đăng ký để lưu lịch sử kiểm tra riêng cho tài khoản của bạn.'}</p>
      {/* Kiểm tra mật khẩu xác nhận khi đăng ký trước khi gọi hàm xác thực. */}
      <form onSubmit={e=>{e.preventDefault();if(mode==='register' && password!==confirmPassword){setMismatch(true);return}setMismatch(false);onSubmit(email,password)}} className="auth-form">
        <label>Email</label><input type="email" autoComplete="email" required value={email} onChange={e=>setEmail(e.target.value)} placeholder="name@example.com"/>
        <label>Mật khẩu</label><input type="password" autoComplete={mode==='login'?'current-password':'new-password'} required minLength={8} value={password} onChange={e=>setPassword(e.target.value)} placeholder="Ít nhất 8 ký tự"/>
        {/* Chỉ hiển thị ô xác nhận mật khẩu trong chế độ đăng ký. */}
        {mode==='register'&&<><label>Nhập lại mật khẩu</label><input type="password" required value={confirmPassword} onChange={e=>setConfirmPassword(e.target.value)}/>{mismatch&&<small>Mật khẩu không khớp.</small>}</>}
        {mode==='register'&&<small>Mật khẩu cần tối thiểu 8 ký tự.</small>}
        {error&&<div className="auth-error">{error}</div>}
        <button className="primary-btn auth-submit" disabled={busy}>{busy?'Đang xử lý...':mode==='login'?'Đăng nhập':'Tạo tài khoản'}</button>
      </form>
      {/* Chuyển đổi giữa đăng nhập và đăng ký. */}
      <div className="auth-switch">{mode==='login'?'Chưa có tài khoản?':'Đã có tài khoản?'} <button onClick={()=>{setMode(mode==='login'?'register':'login')}}>{mode==='login'?'Đăng ký ngay':'Đăng nhập'}</button></div>
      <div className="auth-safe"><LockKeyhole size={14}/> Mật khẩu được băm trước khi lưu. Không lưu mật khẩu dạng văn bản.</div>
    </div>
  </div>
}

// Thẻ thống kê tái sử dụng trên trang tổng quan.
function Stat({icon,label,value,tone}:{icon:React.ReactNode,label:string,value:number,tone:string}) {
  return <div className="stat-card"><div className={`stat-icon ${tone}`}>{icon}</div><div><span>{label}</span><strong>{value}</strong></div><div className="stat-spark">↗</div></div>
}
// Hiển thị một bản ghi lịch sử; chế độ chi tiết bổ sung lý do cảnh báo.
function HistoryRow({item,detailed=false}:{item:HistoryItem,detailed?:boolean}) {
  const cls = item.level.toLowerCase()
  return <div className={`history-row ${detailed?'detailed':''}`}><div className={`history-kind ${item.kind.toLowerCase()}`}>{item.kind === 'SMS' ? <MessageSquareText/> : <Link2/>}</div><div className="history-main"><b>{item.kind === 'SMS' ? 'Phân tích tin nhắn' : 'Kiểm tra đường link'}</b><span>{new Date(item.created_at).toLocaleString('vi-VN')}</span>{detailed && <small>{item.reasons.join(' · ')}</small>}</div><div className={`risk-pill ${cls}`}>{item.level === 'HIGH' ? 'Nguy cơ cao' : item.level === 'REVIEW' ? 'Cần xem xét' : item.level === 'INVALID' ? 'Không hợp lệ' : 'Thấp'}</div><div className="score">{item.score}<small>/100</small></div></div>
}
// Hiển thị điểm rủi ro, điểm thưởng, dấu hiệu và khuyến nghị từ Backend.
function ResultCard({result}:{result:Result}) {
  // Chuyển mức rủi ro thành tên lớp CSS và nhãn tiếng Việt.
  const cls = result.level.toLowerCase()
  const label = result.level === 'HIGH' ? 'Nguy cơ cao' : result.level === 'REVIEW' ? 'Cần xem xét' : result.level === 'INVALID' ? 'Không hợp lệ' : 'Chưa thấy dấu hiệu rõ'
  return <div className={`panel result-card ${cls}`}><div className="result-card-top"><span>KẾT QUẢ PHÂN TÍCH</span><span className={`risk-pill ${cls}`}>{label}</span></div><div className="score-display"><strong>{result.score}</strong><span>/100</span></div><div className="meter"><i style={{width:`${result.score}%`}}/></div>{result.reward_points !== undefined && <p>Điểm thưởng: +{result.reward_points} điểm</p>}<h3>Dấu hiệu được phát hiện</h3><ul>{result.reasons.map((r,i)=><li key={i}><AlertTriangle size={15}/>{r}</li>)}</ul><div className="advice"><ShieldCheck size={19}/><div><b>Khuyến nghị ScamGuard</b><p>{result.advice}</p></div></div></div>
}
// Component hiển thị trạng thái danh sách trống.
function Empty({text}:{text:string}) { return <div className="empty"><div><ShieldCheck size={26}/></div><p>{text}</p></div> }

// Xuất component App để ứng dụng có thể khởi tạo.
export default App
