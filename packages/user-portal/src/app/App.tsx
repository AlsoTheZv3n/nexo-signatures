import { Routes, Route, Navigate, Link, useNavigate } from "react-router-dom";
import { useState, useEffect } from "react";
import { MyInfoPage } from "@/pages/MyInfoPage";
import { MySignaturesPage } from "@/pages/MySignaturesPage";

function isAuthenticated(): boolean { return !!localStorage.getItem("nexo-user-token"); }

function Layout() {
  const navigate = useNavigate();
  return (
    <div className="min-h-screen bg-surface technical-grid">
      <header className="bg-surface-container" style={{ borderBottom: "1px solid rgba(51,65,85,0.3)" }}>
        <div className="max-w-4xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-7 h-7 bg-primary rounded-sm flex items-center justify-center"><span className="text-surface text-xs font-bold">N</span></div>
            <h1 className="font-headline font-bold text-on-surface text-sm tracking-tight">NEXO Signatures</h1>
          </div>
          <nav className="flex items-center gap-6">
            <Link to="/me" className="text-xs text-on-surface-variant hover:text-on-surface font-label uppercase tracking-widest transition-colors">Profil</Link>
            <Link to="/me/signatures" className="text-xs text-on-surface-variant hover:text-on-surface font-label uppercase tracking-widest transition-colors">Signaturen</Link>
            <button onClick={() => { localStorage.removeItem("nexo-user-token"); navigate("/"); }} className="text-xs text-on-surface-variant/50 hover:text-on-surface font-label uppercase tracking-widest transition-colors">Logout</button>
          </nav>
        </div>
      </header>
      <main className="max-w-4xl mx-auto px-6 py-12">
        <Routes>
          <Route path="/me" element={<MyInfoPage />} />
          <Route path="/me/signatures" element={<MySignaturesPage />} />
          <Route path="*" element={<Navigate to="/me" replace />} />
        </Routes>
      </main>
    </div>
  );
}

function LoginPage() {
  const navigate = useNavigate();
  const [email, setEmail] = useState(""); const [tenantId, setTenantId] = useState("");
  async function handleLogin(e: React.FormEvent) {
    e.preventDefault();
    const r = await fetch("/api/v1/auth/token", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ m365_tenant_id: tenantId, user_id: email, email, role: "user" }) });
    const d = await r.json(); localStorage.setItem("nexo-user-token", d.access_token); navigate("/me");
  }
  return (
    <div className="min-h-screen flex items-center justify-center bg-surface technical-grid">
      <div className="w-full max-w-sm bg-surface-container/80 backdrop-blur-xl p-10" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
        <div className="text-center mb-8">
          <div className="w-10 h-10 bg-primary rounded-sm flex items-center justify-center mx-auto mb-3"><span className="text-surface font-bold text-sm">N</span></div>
          <h1 className="text-2xl font-bold text-on-surface font-headline tracking-tight">NEXO Signatures</h1>
          <p className="text-[10px] text-on-surface-variant font-label uppercase tracking-widest mt-1">User Portal</p>
        </div>
        <form onSubmit={handleLogin} className="space-y-5">
          <input type="text" value={tenantId} onChange={(e) => setTenantId(e.target.value)} placeholder="Tenant ID" className="w-full px-0 py-3 bg-transparent text-on-surface text-sm outline-none placeholder:text-on-surface-variant/40" style={{ borderBottom: "2px solid #334155" }} required />
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="Ihre E-Mail" className="w-full px-0 py-3 bg-transparent text-on-surface text-sm outline-none placeholder:text-on-surface-variant/40" style={{ borderBottom: "2px solid #334155" }} required />
          <button type="submit" className="w-full py-3 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim transition-colors">Anmelden</button>
        </form>
      </div>
    </div>
  );
}

export function App() {
  const [authed, setAuthed] = useState(isAuthenticated());
  useEffect(() => { const c = () => setAuthed(isAuthenticated()); window.addEventListener("storage", c); return () => window.removeEventListener("storage", c); }, []);
  return <Routes><Route path="/" element={authed ? <Navigate to="/me" replace /> : <LoginPage />} /><Route path="/*" element={authed ? <Layout /> : <Navigate to="/" replace />} /></Routes>;
}
