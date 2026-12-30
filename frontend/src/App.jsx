import { useEffect, useRef, useState } from 'react'
import { BrowserRouter, Navigate, NavLink, Route, Routes, useNavigate } from 'react-router-dom'
import ReactMarkdown from 'react-markdown'
import {
  Archive, ArrowLeft, ArrowUp, BarChart3, Brain, Check, ChevronDown,
  CircleHelp, FileText, Github, LayoutDashboard, Library, LogOut,
  Menu, Moon, Plus, Search, Send, Settings, Sparkles, Sun,
  UserRound, X,
} from 'lucide-react'
import { api, API_URL } from './api'
import Logo from './components/Logo'
import DocumentCard from './components/DocumentCard'
import SearchBox from './components/SearchBox'
import UploadArea from './components/UploadArea'
import CitationCard from './components/CitationCard'
import DocumentPreview from './components/DocumentPreview'
import QuizCard from './components/QuizCard'
import ResultCard from './components/ResultCard'
import ProfileForm from './components/ProfileForm'
import PasswordForm from './components/PasswordForm'
import AccountDeletion from './components/AccountDeletion'
import LoadingSkeleton from './components/LoadingSkeleton'
import { getThemePreference, setThemePreference } from './utils/themePreference'
import { buildDocumentQuery } from './utils/documentFilters'
import { consumeSseResponse } from './utils/sse'

const navigation = [
  { to: '/dashboard', label: 'Overview', icon: LayoutDashboard },
  { to: '/library', label: 'Documents', icon: Library },
  { to: '/chat', label: 'AI Chat', icon: Brain },
  { to: '/quiz', label: 'Quiz studio', icon: CircleHelp },
  { to: '/resume', label: 'Resume analyser', icon: UserRound },
  { to: '/compare', label: 'Compare', icon: Archive },
]


function Landing() {
  const navigate = useNavigate()
  return (
    <main className="min-h-screen bg-ivory text-charcoal">
      <nav className="mx-auto flex max-w-7xl items-center justify-between px-6 py-6 lg:px-10">
        <Logo />
        <div className="flex items-center gap-3">
          <button className="hidden rounded-xl px-4 py-2 text-sm font-semibold text-muted sm:block" onClick={() => navigate('/login')}>Sign in</button>
          <button className="rounded-xl bg-charcoal px-4 py-2.5 text-sm font-semibold text-white" onClick={() => navigate('/register')}>Get started</button>
        </div>
      </nav>
      <section className="mx-auto grid max-w-7xl items-center gap-12 px-6 pb-16 pt-12 lg:grid-cols-[1.05fr_.95fr] lg:px-10 lg:pt-20">
        <div>
          <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-lavender/15 bg-lavenderSoft px-3 py-1.5 text-xs font-bold text-lavender">
            <Sparkles size={13} /> Grounded document intelligence
          </div>
          <h1 className="max-w-3xl text-5xl font-semibold leading-[1.05] tracking-[-0.055em] md:text-7xl">
            Your documents,<br /><span className="text-lavender">ready to talk.</span>
          </h1>
          <p className="mt-7 max-w-xl text-lg leading-8 text-muted">
            Understand PDFs, reports, resumes and lecture notes with answers grounded in every page and backed by clear citations.
          </p>
          <div className="mt-9 flex flex-wrap gap-3">
            <button className="rounded-2xl bg-lavender px-5 py-3.5 text-sm font-bold text-white shadow-[0_12px_30px_rgba(136,117,217,.22)]" onClick={() => navigate('/register')}>
              Start for free
            </button>
            <button className="rounded-2xl border border-black/10 bg-white px-5 py-3.5 text-sm font-bold" onClick={() => navigate('/chat')}>
              View workspace
            </button>
          </div>
        </div>
        <div className="relative">
          <div className="rounded-[30px] border border-black/[0.06] bg-white p-3 shadow-soft">
            <div className="rounded-[22px] border border-black/[0.05] bg-[#FBFAF7] p-5">
              <div className="mb-5 flex items-center justify-between">
                <div className="h-2 w-24 rounded-full bg-charcoal/10" />
                <div className="flex gap-1"><i className="h-2 w-2 rounded-full bg-charcoal/10" /><i className="h-2 w-2 rounded-full bg-lavender/30" /></div>
              </div>
              <div className="flex gap-3 rounded-2xl bg-white p-4 shadow-[0_5px_20px_rgba(37,36,49,.05)]">
                <span className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-lavenderSoft text-lavender"><FileText size={18} /></span>
                <div className="min-w-0 flex-1">
                  <div className="h-2 w-32 rounded-full bg-charcoal/15" />
                  <div className="mt-3 h-2 w-full rounded-full bg-charcoal/[0.07]" />
                  <div className="mt-2 h-2 w-3/4 rounded-full bg-charcoal/[0.07]" />
                </div>
              </div>
              <div className="ml-12 mt-5 rounded-2xl rounded-tl-md bg-lavender p-4 text-sm leading-6 text-white">
                Thermodynamics focuses on energy transfer and the relationships between heat, work and internal energy.
                <div className="mt-3 flex gap-2 border-t border-white/15 pt-3 text-[11px] text-white/80"><Check size={14} /> Physics Textbook · Page 42</div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </main>
  )
}

function AuthPage({ mode }) {
  const navigate = useNavigate()
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const register = mode === 'register'

  async function submit(event) {
    event.preventState?.()
    event.preventDefault()
    setError('')
    try {
      if (register) await api('/api/auth/register', { method: 'POST', body: JSON.stringify({ name, email, password }) })
      const result = await api('/api/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) })
      localStorage.setItem('documind_token', result.access_token)
      navigate('/dashboard')
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <main className="grid min-h-screen bg-ivory lg:grid-cols-2">
      <div className="hidden flex-col justify-between bg-charcoal p-10 text-white lg:flex">
        <Logo />
        <blockquote className="max-w-md text-4xl font-medium leading-tight tracking-tight">Think across every page, not just the first answer.</blockquote>
        <p className="text-sm text-white/50">Private, citation-first document intelligence.</p>
      </div>
      <div className="flex items-center justify-center px-6">
        <form onSubmit={submit} className="w-full max-w-sm">
          <button type="button" className="mb-10 flex items-center gap-2 text-sm font-semibold text-muted" onClick={() => navigate('/')}><ArrowLeft size={16} /> Back</button>
          <h1 className="text-3xl font-semibold tracking-tight">{register ? 'Create your workspace' : 'Welcome back'}</h1>
          <p className="mt-2 text-sm text-muted">{register ? 'Start understanding documents in seconds.' : 'Continue to your document workspace.'}</p>
          <div className="mt-8 space-y-4">
            {register && <label className="field">Name<input value={name} onChange={e => setName(e.target.value)} required minLength={2} placeholder="Alex Morgan" /></label>}
            <label className="field">Email<input type="email" value={email} onChange={e => setEmail(e.target.value)} required placeholder="alex@company.com" /></label>
            <label className="field">Password<input type="password" value={password} onChange={e => setPassword(e.target.value)} required minLength={8} placeholder="At least 8 characters" /></label>
          </div>
          {error && <p className="mt-4 rounded-xl bg-red-50 px-3 py-2 text-sm text-red-600">{error}</p>}
          <button className="mt-6 w-full rounded-xl bg-lavender px-4 py-3.5 text-sm font-bold text-white">{register ? 'Create account' : 'Sign in'}</button>
          <p className="mt-5 text-center text-sm text-muted">{register ? 'Already have an account?' : 'New to DocuMind?'}{' '}<button type="button" className="font-bold text-charcoal" onClick={() => navigate(register ? '/login' : '/register')}>{register ? 'Sign in' : 'Create account'}</button></p>
        </form>
      </div>
    </main>
  )
}

function Protected({ children }) {
  return localStorage.getItem('documind_token') ? children : <Navigate to="/login" replace />
}

function Shell() {
  const navigate = useNavigate()
  const [open, setOpen] = useState(false)
  const [dark, setDark] = useState(getThemePreference() === 'dark')

  useEffect(() => {
    document.documentElement.classList.toggle('dark', dark)
  }, [dark])

  function toggleTheme() {
    const next = !dark
    setDark(next)
    setThemePreference(next ? 'dark' : 'light')
  }

  return (
    <div className="min-h-screen bg-ivory text-charcoal dark:bg-[#1C1B21] dark:text-[#F4F2EE]">
      <a href="#main-content" className="skip-link">Skip to main content</a>
      {open && <button className="fixed inset-0 z-40 bg-black/30 lg:hidden" aria-label="Close menu" onClick={() => setOpen(false)} />}
      <aside className={`sidebar ${open ? 'translate-x-0' : '-translate-x-full'} lg:translate-x-0`}>
        <div className="flex h-16 items-center justify-between px-5">
          <Logo />
          <button className="lg:hidden" onClick={() => setOpen(false)}><X size={18} /></button>
        </div>
        <nav className="mt-3 space-y-1 px-3">
          {navigation.map(item => (
            <NavLink key={item.to} to={item.to} onClick={() => setOpen(false)} className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}>
              <item.icon size={18} /><span>{item.label}</span>
            </NavLink>
          ))}
        </nav>
        <div className="mt-auto p-3">
          <NavLink to="/settings" className="sidebar-link"><Settings size={18} /><span>Settings</span></NavLink>
          <button className="mt-1 flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-semibold text-muted" onClick={() => { localStorage.removeItem('documind_token'); navigate('/login') }}>
            <LogOut size={18} /> Sign out
          </button>
        </div>
      </aside>
      <main id="main-content" tabIndex="-1" className="lg:pl-[238px]">
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-black/[0.055] bg-ivory/90 px-4 backdrop-blur-xl dark:border-white/[0.07] dark:bg-[#1C1B21]/90 sm:px-7">
          <button className="lg:hidden" onClick={() => setOpen(true)}><Menu size={21} /></button>
          <div className="hidden items-center gap-2 text-xs text-muted sm:flex"><Search size={14} /> Search workspace <kbd className="rounded-md border border-black/10 px-1.5 py-0.5">⌘ K</kbd></div>
          <div className="ml-auto flex items-center gap-2">
            <button className="icon-button" onClick={toggleTheme} aria-label="Toggle theme">{dark ? <Sun size={17} /> : <Moon size={17} />}</button>
            <div className="grid h-8 w-8 place-items-center rounded-full bg-lavender text-xs font-bold text-white">AM</div>
          </div>
        </header>
        <Routes>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/library" element={<LibraryPage />} />
          <Route path="/chat" element={<ChatPage />} />
          <Route path="/quiz" element={<QuizPage />} />
          <Route path="/resume" element={<ResumePage />} />
          <Route path="/compare" element={<ComparePage />} />
          <Route path="/settings" element={<SettingsPage />} />
          <Route path="*" element={<Page title="Page not found" description="This workspace page does not exist."><EmptyState icon={LayoutDashboard} title="Nothing here" text="Return to Overview from the navigation." /></Page>} />
        </Routes>
      </main>
    </div>
  )
}

function Page({ title, description, children, action }) {
  return (
    <section className="mx-auto max-w-[1180px] px-4 py-7 sm:px-7 lg:px-9">
      <div className="mb-7 flex items-end justify-between gap-4">
        <div><h1 className="text-2xl font-semibold tracking-tight sm:text-[28px]">{title}</h1>{description && <p className="mt-1.5 text-sm text-muted">{description}</p>}</div>
        {action}
      </div>
      {children}
    </section>
  )
}


function Dashboard() {
  const [documents, setDocuments] = useState([])
  useEffect(() => { api('/api/documents').then(setDocuments).catch(() => setDocuments([])) }, [])
  const navigate = useNavigate()
  return (
    <Page title="Good morning, Alex" description="Here’s what’s happening across your workspace." action={<button className="primary-button" onClick={() => navigate('/library')}><Plus size={16} /> Add document</button>}>
      <UploadArea onUploaded={() => api('/api/documents').then(setDocuments)} />
      <div className="mt-7 grid gap-4 lg:grid-cols-3">
        {[
          { title: 'Chat with documents', text: 'Ask grounded questions', icon: Brain, to: '/chat', color: 'lavenderSoft' },
          { title: 'Create a quiz', text: 'Generate practice questions', icon: CircleHelp, to: '/quiz', color: 'sidebar' },
          { title: 'Compare sources', text: 'Find similarities and gaps', icon: Archive, to: '/compare', color: 'sidebar' },
        ].map(card => (
          <button key={card.title} className="action-card" onClick={() => navigate(card.to)}>
            <span className={`grid h-10 w-10 place-items-center rounded-xl ${card.color === 'lavenderSoft' ? 'bg-lavenderSoft text-lavender' : 'bg-sidebar text-charcoal'}`}><card.icon size={18} /></span>
            <div className="ml-3 text-left"><p className="text-sm font-bold">{card.title}</p><p className="mt-1 text-xs text-muted">{card.text}</p></div>
            <ArrowUp className="ml-auto rotate-45 text-muted" size={16} />
          </button>
        ))}
      </div>
      <div className="mt-7">
        <div className="mb-3 flex items-center justify-between"><h2 className="text-sm font-bold">Recent documents</h2><button className="text-xs font-bold text-lavender" onClick={() => navigate('/library')}>View all</button></div>
        {documents.length ? <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">{documents.slice(0, 6).map(doc => <DocumentCard key={doc.id} document={doc} />)}</div> : <EmptyState icon={FileText} title="No documents yet" text="Upload your first document to begin." />}
      </div>
    </Page>
  )
}


function LibraryPage() {
  const [documents, setDocuments] = useState([])
  const [loading, setLoading] = useState(true)
  const [previewId, setPreviewId] = useState('')
  const [query, setQuery] = useState('')
  const [fileType, setFileType] = useState('')
  const [status, setStatus] = useState('')
  const [sortBy, setSortBy] = useState('created_at')
  const [order, setOrder] = useState('desc')
  async function load() {
    setLoading(true)
    try {
      const filters = buildDocumentQuery({ search: query, fileType, status, sortBy, order })
      setDocuments(await api(`/api/documents?${filters}`))
    } catch { setDocuments([]) }
    finally { setLoading(false) }
  }
  useEffect(() => { load(); const interval = setInterval(load, 4000); return () => clearInterval(interval) }, [query, fileType, status, sortBy, order])
  async function remove(id) { await api(`/api/documents/${id}`, { method: 'DELETE' }); load() }
  return (
    <Page title="Document library" description="Organise and manage everything you’ve uploaded." action={<label className="primary-button cursor-pointer"><Plus size={16} /> Upload<input type="file" multiple accept=".pdf,.docx,.txt" className="hidden" onChange={async e => { for (const file of e.target.files) { const form = new FormData(); form.append('file', file); await api('/api/documents/upload', { method: 'POST', body: form }) }; load() }} /></label>}>
      <div className="mb-5 flex flex-wrap items-center gap-3">
        <SearchBox value={query} onChange={setQuery} placeholder="Search documents" label="Search documents" />
        <select className="library-select" value={fileType} onChange={e => setFileType(e.target.value)} aria-label="Filter by file type">
          <option value="">All types</option><option value="pdf">PDF</option><option value="docx">DOCX</option><option value="txt">TXT</option>
        </select>
        <select className="library-select" value={status} onChange={e => setStatus(e.target.value)} aria-label="Filter by processing status">
          <option value="">All statuses</option><option value="uploading">Uploading</option><option value="processing">Processing</option><option value="ready">Ready</option><option value="failed">Failed</option>
        </select>
        <select className="library-select" value={sortBy} onChange={e => setSortBy(e.target.value)} aria-label="Sort documents by">
          <option value="created_at">Newest</option><option value="name">Name</option><option value="size_bytes">Size</option><option value="file_type">Type</option>
        </select>
        <button className="library-select" onClick={() => setOrder(value => value === 'asc' ? 'desc' : 'asc')} aria-label={`Sort ${order === 'asc' ? 'descending' : 'ascending'}`}>
          {order === 'asc' ? 'Ascending' : 'Descending'}
        </button>
      </div>
      {loading ? <div className="rounded-2xl border border-black/[0.055] bg-white p-5 dark:border-white/10 dark:bg-white/5"><LoadingSkeleton lines={4} /></div> : documents.length ? <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">{documents.map(doc => <DocumentCard key={doc.id} document={doc} onDelete={remove} onPreview={setPreviewId} />)}</div> : <EmptyState icon={Library} title="No documents found" text="Upload a PDF, DOCX or TXT file to start." />}
      <DocumentPreview documentId={previewId} onClose={() => setPreviewId('')} />
    </Page>
  )
}

function EmptyState({ icon: Icon, title, text }) {
  return (
    <div className="grid min-h-48 place-items-center rounded-2xl border border-dashed border-black/10 bg-white/40 p-8 text-center dark:border-white/10">
      <div><span className="mx-auto grid h-11 w-11 place-items-center rounded-2xl bg-lavenderSoft text-lavender"><Icon size={19} /></span><h3 className="mt-3 text-sm font-bold">{title}</h3><p className="mt-1 text-xs text-muted">{text}</p></div>
    </div>
  )
}

function ChatPage() {
  const [documents, setDocuments] = useState([])
  const [selected, setSelected] = useState([])
  const [conversations, setConversations] = useState([])
  const [conversationId, setConversationId] = useState('')
  const [messages, setMessages] = useState([])
  const [question, setQuestion] = useState('')
  const [busy, setBusy] = useState(false)
  const streamController = useRef(null)
  const [pageMin, setPageMin] = useState('')
  const [pageMax, setPageMax] = useState('')
  const bottom = useRef(null)

  useEffect(() => {
    api('/api/documents').then(docs => setDocuments(docs.filter(doc => doc.status === 'ready'))).catch(() => {})
    api('/api/chat/conversations').then(setConversations).catch(() => {})
  }, [])

  useEffect(() => bottom.current?.scrollIntoView({ behavior: 'smooth' }), [messages])

  async function createConversation() {
    if (!selected.length) return
    const result = await api('/api/chat/conversations', {
      method: 'POST',
      body: JSON.stringify({ title: 'Document conversation', document_ids: selected }),
    })
    setConversationId(result.id)
    setConversations(items => [result, ...items])
    setMessages([])
  }

  async function send(event) {
    event.preventDefault()
    if (!question.trim()) return
    let id = conversationId
    if (!id) {
      if (!selected.length) return
      const result = await api('/api/chat/conversations', {
        method: 'POST',
        body: JSON.stringify({ title: 'Document conversation', document_ids: selected }),
      })
      id = result.id
      setConversationId(id)
    }
    const value = question
    setQuestion('')
    setMessages(items => [...items, { role: 'user', content: value }])
    setBusy(true)
    streamController.current = new AbortController()
    setMessages(items => [...items, { role: 'assistant', content: '', citations: [] }])
    try {
      const token = localStorage.getItem('documind_token')
      const response = await fetch(`${API_URL}/api/chat/conversations/${id}/messages/stream`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          question: value,
          document_ids: selected,
          page_min: pageMin ? Number(pageMin) : null,
          page_max: pageMax ? Number(pageMax) : null,
        }),
        signal: streamController.current.signal,
      })
      await consumeSseResponse(response, event => {
        if (event.type === 'token') {
          setMessages(items => items.map((message, index) => index === items.length - 1
            ? { ...message, content: message.content + event.text }
            : message))
        }
        if (event.type === 'done') {
          setMessages(items => items.map((message, index) => index === items.length - 1
            ? { ...message, citations: event.citations || [] }
            : message))
        }
      }, streamController.current.signal)
    } catch (err) {
      if (err.name !== 'AbortError') {
        setMessages(items => items.map((message, index) => index === items.length - 1
          ? { ...message, content: message.content || err.message }
          : message))
      }
    } finally { setBusy(false) }
  }

  async function openConversation(id) {
    const result = await api(`/api/chat/conversations/${id}`)
    setConversationId(id)
    setSelected(result.document_ids)
    setMessages(result.messages)
  }

  function toggleDocument(id) {
    setSelected(items => items.includes(id) ? items.filter(item => item !== id) : [...items, id])
  }

  return (
    <div className="flex h-[calc(100vh-64px)] overflow-hidden">
      <aside className="hidden w-64 shrink-0 border-r border-black/[0.055] p-4 xl:block dark:border-white/[0.07]">
        <button className="primary-button w-full" onClick={createConversation}><Plus size={16} /> New conversation</button>
        <p className="mb-2 mt-6 px-2 text-[10px] font-bold uppercase tracking-[0.16em] text-muted">Recent</p>
        <div className="space-y-1">
          {conversations.map(item => <button key={item.id} className="w-full truncate rounded-xl px-3 py-2.5 text-left text-xs font-semibold hover:bg-white dark:hover:bg-white/5" onClick={() => openConversation(item.id)}>{item.title}</button>)}
        </div>
      </aside>
      <section className="flex min-w-0 flex-1 flex-col">
        <div className="border-b border-black/[0.055] px-5 py-3 dark:border-white/[0.07]">
          <div className="flex items-center gap-2 overflow-x-auto">
            <span className="shrink-0 text-xs font-bold text-muted">Sources</span>
            {documents.map(doc => <button key={doc.id} onClick={() => toggleDocument(doc.id)} className={`source-chip ${selected.includes(doc.id) ? 'selected' : ''}`}><FileText size={13} />{doc.name}</button>)}
            <label className="ml-2 flex shrink-0 items-center gap-1 text-[11px] text-muted">Page
              <input type="number" min="1" value={pageMin} onChange={e => setPageMin(e.target.value)} aria-label="Minimum page" className="h-8 w-16 rounded-lg border border-black/[0.07] bg-white px-2 text-xs outline-none dark:border-white/10 dark:bg-white/5" />
              to
              <input type="number" min="1" value={pageMax} onChange={e => setPageMax(e.target.value)} aria-label="Maximum page" className="h-8 w-16 rounded-lg border border-black/[0.07] bg-white px-2 text-xs outline-none dark:border-white/10 dark:bg-white/5" />
            </label>
          </div>
        </div>
        <div className="flex-1 overflow-y-auto px-4 py-6 sm:px-8">
          <div className="mx-auto max-w-3xl space-y-5">
            {!messages.length && <div className="mx-auto max-w-lg py-20 text-center"><span className="mx-auto grid h-14 w-14 place-items-center rounded-2xl bg-lavenderSoft text-lavender"><Brain size={24} /></span><h2 className="mt-5 text-xl font-semibold">What would you like to know?</h2><p className="mt-2 text-sm leading-6 text-muted">Select one or more documents, then ask for summaries, explanations or comparisons.</p></div>}
            {messages.map((message, index) => (
              <div key={index} className={`message-row ${message.role}`}>
                {message.role === 'assistant' && <span className="message-avatar"><Brain size={15} /></span>}
                <div className="message-content">
                  <div className="prose prose-sm max-w-none dark:prose-invert"><ReactMarkdown>{message.content}</ReactMarkdown></div>
                  {message.citations?.length > 0 && <div className="mt-4 space-y-2">{message.citations.map((citation, citationIndex) => <CitationCard key={citationIndex} citation={citation} />)}</div>}
                </div>
              </div>
            ))}
            {busy && <div className="message-row assistant"><span className="message-avatar"><Brain size={15} /></span><div className="message-content flex gap-1.5 py-4"><i className="typing-dot" /><i className="typing-dot" /><i className="typing-dot" /></div></div>}
            <div ref={bottom} />
          </div>
        </div>
        <form onSubmit={send} className="px-4 pb-4 sm:px-8">
          <div className="mx-auto flex max-w-3xl items-end gap-2 rounded-2xl border border-black/[0.08] bg-white p-2 shadow-soft dark:border-white/10 dark:bg-[#25242B]">
            <textarea value={question} onChange={e => setQuestion(e.target.value)} onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(e) } }} rows={1} placeholder={selected.length ? 'Ask about the selected documents…' : 'Select a document to begin…'} className="max-h-32 min-h-11 flex-1 resize-none border-0 bg-transparent px-3 py-3 text-sm outline-none" />
            {busy ? (
              <button type="button" onClick={() => streamController.current?.abort()} className="h-10 shrink-0 rounded-xl border border-red-200 px-3 text-xs font-bold text-red-500">Stop</button>
            ) : (
              <button disabled={!question.trim()} className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-lavender text-white disabled:opacity-40"><ArrowUp size={18} /></button>
            )}
          </div>
        </form>
      </section>
    </div>
  )
}

function QuizPage() {
  const [documents, setDocuments] = useState([])
  const [selected, setSelected] = useState([])
  const [count, setCount] = useState(10)
  const [difficulty, setDifficulty] = useState('medium')
  const [type, setType] = useState('multiple_choice')
  const [quiz, setQuiz] = useState(null)
  const [busy, setBusy] = useState(false)
  const [history, setHistory] = useState([])
  async function loadHistory() {
    try { setHistory(await api('/api/tools/quizzes')) } catch { setHistory([]) }
  }
  useEffect(() => {
    api('/api/documents').then(docs => setDocuments(docs.filter(doc => doc.status === 'ready'))).catch(() => {})
    loadHistory()
  }, [])
  async function openQuiz(id) {
    try { setQuiz(await api(`/api/tools/quizzes/${id}`)) } catch {}
  }
  async function removeQuiz(id) {
    await api(`/api/tools/quizzes/${id}`, { method: 'DELETE' })
    loadHistory()
  }
  async function generate() {
    if (!selected.length) return
    setBusy(true)
    try { setQuiz(await api('/api/tools/quiz', { method: 'POST', body: JSON.stringify({ document_ids: selected, count, difficulty, type }) })) } finally { setBusy(false) }
  }
  return (
    <Page title="Quiz studio" description="Turn documents into focused practice assessments." action={quiz && <button className="secondary-button" onClick={() => { setQuiz(null); loadHistory() }}>Create another</button>}>
      {!quiz ? <><div className="grid gap-5 lg:grid-cols-[320px_1fr]"><aside className="panel"><h2 className="panel-title">Configure quiz</h2><DocumentSelector documents={documents} selected={selected} setSelected={setSelected} /><label className="field mt-5">Difficulty<select value={difficulty} onChange={e => setDifficulty(e.target.value)}><option>easy</option><option>medium</option><option>hard</option></select></label><label className="field mt-4">Question type<select value={type} onChange={e => setType(e.target.value)}><option value="multiple_choice">Multiple choice</option><option value="true_false">True / false</option><option value="short_answer">Short answer</option><option value="long_answer">Long answer</option><option value="mixed">Mixed</option></select></label><label className="field mt-4">Number of questions<input type="number" min="1" max="50" value={count} onChange={e => setCount(Number(e.target.value))} /></label><button disabled={!selected.length || busy} className="primary-button mt-5 w-full" onClick={generate}><Sparkles size={16} />{busy ? 'Generating…' : 'Generate quiz'}</button></aside><div className="panel min-h-96"><EmptyState icon={CircleHelp} title="Ready to test" text="Choose sources and configure your assessment." /></div></div>{history.length > 0 && <div className="mt-7"><h2 className="mb-3 text-sm font-bold">Saved quizzes</h2><div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">{history.map(item => <QuizCard key={item.id} quiz={item} onOpen={openQuiz} onDelete={removeQuiz} />)}</div></div>}</> :
        <div className="grid gap-5 lg:grid-cols-[220px_1fr]"><aside className="panel h-fit"><p className="text-xs text-muted">Assessment</p><h2 className="mt-1 text-lg font-bold">{quiz.title}</h2><p className="mt-4 text-xs text-muted">{quiz.questions.length} questions</p></aside><div className="space-y-3">{quiz.questions.map((item, index) => <article key={item.id} className="panel"><div className="flex gap-3"><span className="grid h-7 w-7 shrink-0 place-items-center rounded-lg bg-lavenderSoft text-xs font-bold text-lavender">{index + 1}</span><div><p className="text-sm font-bold">{item.question}</p>{item.options?.length > 0 && <div className="mt-3 grid gap-2 sm:grid-cols-2">{item.options.map((option, i) => <span key={i} className="rounded-xl border border-black/[0.07] px-3 py-2 text-xs dark:border-white/10">{option}</span>)}</div>}<details className="mt-3 text-xs text-muted"><summary className="cursor-pointer font-bold text-lavender">Reveal answer</summary><p className="mt-2">{item.correct_answer}</p></details></div></div></article>)}</div></div>}
    </Page>
  )
}

function DocumentSelector({ documents, selected, setSelected }) {
  return <div className="mt-3 space-y-2">{documents.length ? documents.map(doc => <button key={doc.id} onClick={() => setSelected(items => items.includes(doc.id) ? items.filter(id => id !== doc.id) : [...items, doc.id])} className={`document-select ${selected.includes(doc.id) ? 'selected' : ''}`}><FileText size={15} /><span className="truncate">{doc.name}</span>{selected.includes(doc.id) && <Check size={14} />}</button>) : <p className="text-xs text-muted">No processed documents available.</p>}</div>
}

function ResumePage() {
  const [documents, setDocuments] = useState([])
  const [resumeId, setResumeId] = useState('')
  const [jobDescription, setJobDescription] = useState('')
  const [result, setResult] = useState(null)
  const [busy, setBusy] = useState(false)
  useEffect(() => { api('/api/documents').then(docs => setDocuments(docs.filter(doc => doc.status === 'ready'))).catch(() => {}) }, [])
  async function analyse() {
    setBusy(true)
    try { setResult(await api('/api/tools/resume/analyze', { method: 'POST', body: JSON.stringify({ resume_document_id: resumeId, job_description: jobDescription }) })) } finally { setBusy(false) }
  }
  return (
    <Page title="Resume analyser" description="Compare a resume with a target role and identify gaps." action={result && <button className="secondary-button" onClick={() => setResult(null)}>Analyse another</button>}>
      {!result ? <div className="grid gap-5 lg:grid-cols-2"><section className="panel"><h2 className="panel-title">1. Select your resume</h2><DocumentSelector documents={documents} selected={resumeId ? [resumeId] : []} setSelected={items => setResumeId(items[0] || '')} /><p className="mt-3 text-xs text-muted">Upload a PDF, DOCX or TXT resume in the document library.</p></section><section className="panel"><h2 className="panel-title">2. Paste job description</h2><textarea className="mt-4 h-52 w-full resize-none rounded-xl border border-black/[0.07] bg-[#FBFAF7] p-4 text-sm outline-none focus:border-lavender dark:border-white/10 dark:bg-white/5" value={jobDescription} onChange={e => setJobDescription(e.target.value)} placeholder="Responsibilities, requirements and preferred qualifications…" /><button disabled={!resumeId || jobDescription.length < 20 || busy} className="primary-button mt-4" onClick={analyse}><BarChart3 size={16} />{busy ? 'Analysing…' : 'Analyse match'}</button></section></div> :
        <div className="grid gap-5 lg:grid-cols-3"><ResultCard title="Strengths" items={result.strengths} /><ResultCard title="Missing skills" items={result.missing_skills} accent /><ResultCard title="Suggestions" items={result.suggestions} />{result.relevant_keywords?.length > 0 && <section className="panel lg:col-span-3"><h2 className="panel-title">Relevant keywords</h2><div className="mt-4 flex flex-wrap gap-2">{result.relevant_keywords.map(keyword => <span key={keyword} className="rounded-full bg-lavenderSoft px-3 py-1.5 text-xs font-bold text-lavender">{keyword}</span>)}</div></section>}</div>}
    </Page>
  )
}


function ComparePage() {
  const [documents, setDocuments] = useState([])
  const [selected, setSelected] = useState([])
  const [result, setResult] = useState(null)
  const [busy, setBusy] = useState(false)
  useEffect(() => { api('/api/documents').then(docs => setDocuments(docs.filter(doc => doc.status === 'ready'))).catch(() => {}) }, [])
  async function compare() {
    setBusy(true)
    try { setResult(await api('/api/tools/compare', { method: 'POST', body: JSON.stringify({ document_ids: selected }) })) } finally { setBusy(false) }
  }
  return (
    <Page title="Document comparison" description="Compare up to ten documents for overlap, gaps and contradictions." action={result && <button className="secondary-button" onClick={() => setResult(null)}>Compare again</button>}>
      {!result ? <div className="grid gap-5 lg:grid-cols-[360px_1fr]"><aside className="panel"><h2 className="panel-title">Select documents</h2><DocumentSelector documents={documents} selected={selected} setSelected={setSelected} /><button disabled={selected.length < 2 || busy} className="primary-button mt-5 w-full" onClick={compare}><Archive size={16} />{busy ? 'Comparing…' : 'Compare documents'}</button></aside><div className="panel min-h-96"><EmptyState icon={Archive} title="A side-by-side understanding" text="Select at least two documents to identify differences and contradictions." /></div></div> :
        <div className="grid gap-5 md:grid-cols-2"><ResultCard title="Similarities" items={result.similarities} /><ResultCard title="Differences" items={result.differences} /><ResultCard title="Missing information" items={result.missing_information} /><ResultCard title="Contradictions" items={result.contradictions} /></div>}
    </Page>
  )
}

function SettingsPage() {
  const [theme, setTheme] = useState(getThemePreference())
  function setPreference(value) {
    setTheme(setThemePreference(value))
  }
  return (
    <Page title="Settings" description="Personalise your DocuMind workspace.">
      <div className="grid max-w-3xl gap-4"><ProfileForm /><PasswordForm /><section className="panel"><h2 className="panel-title">Appearance</h2><p className="mt-1 text-xs text-muted">Choose how DocuMind looks on this device.</p><div className="mt-4 flex gap-3"><button onClick={() => setPreference('light')} className={`theme-option ${theme === 'light' ? 'selected' : ''}`}><Sun size={17} /> Light</button><button onClick={() => setPreference('dark')} className={`theme-option ${theme === 'dark' ? 'selected' : ''}`}><Moon size={17} /> Dark</button></div></section><section className="panel"><h2 className="panel-title">AI configuration</h2><p className="mt-2 text-sm leading-6 text-muted">The backend uses <code>OPENAI_API_KEY</code> when configured. Without a key, it remains grounded through local extractive responses and clearly labels fallback behavior.</p></section><AccountDeletion /></div>
    </Page>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/login" element={<AuthPage mode="login" />} />
        <Route path="/register" element={<AuthPage mode="register" />} />
        <Route path="/*" element={<Protected><Shell /></Protected>} />
      </Routes>
    </BrowserRouter>
  )
}
