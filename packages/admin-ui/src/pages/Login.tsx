import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuthStore } from "@/stores/auth";
import { api } from "@/lib/api";

export function LoginPage() {
  const navigate = useNavigate();
  const login = useAuthStore((s) => s.login);
  const [email, setEmail] = useState("");
  const [tenantId, setTenantId] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleLogin(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const response = await api.post("/auth/token", {
        m365_tenant_id: tenantId,
        user_id: email,
        email: email,
        role: "admin",
      });
      login(
        response.data.access_token,
        { id: email, email, name: email.split("@")[0] ?? "", role: "admin" },
        tenantId
      );
      navigate("/dashboard");
    } catch {
      setError("Anmeldung fehlgeschlagen.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-surface technical-grid">
      <div className="w-full max-w-md bg-surface-container/80 backdrop-blur-xl p-10" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
        <div className="text-center mb-10">
          <div className="w-12 h-12 bg-primary rounded-sm flex items-center justify-center mx-auto mb-4">
            <span className="material-symbols-outlined text-surface font-bold" style={{ fontSize: "24px" }}>mail</span>
          </div>
          <h1 className="text-3xl font-bold text-on-surface font-headline tracking-tight">NEXO Signatures</h1>
          <p className="text-xs text-on-surface-variant font-label uppercase tracking-widest mt-2">Admin Console</p>
        </div>

        <form onSubmit={handleLogin} className="space-y-6">
          <div>
            <label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">M365 Tenant ID</label>
            <input
              type="text"
              value={tenantId}
              onChange={(e) => setTenantId(e.target.value)}
              placeholder="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
              className="w-full px-0 py-3 bg-transparent text-on-surface text-sm font-body outline-none placeholder:text-on-surface-variant/40"
              style={{ borderBottom: "2px solid #334155" }}
              onFocus={(e) => (e.target.style.borderBottomColor = "#60a5fa")}
              onBlur={(e) => (e.target.style.borderBottomColor = "#334155")}
              required
            />
          </div>
          <div>
            <label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">E-Mail</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="admin@firma.ch"
              className="w-full px-0 py-3 bg-transparent text-on-surface text-sm font-body outline-none placeholder:text-on-surface-variant/40"
              style={{ borderBottom: "2px solid #334155" }}
              onFocus={(e) => (e.target.style.borderBottomColor = "#60a5fa")}
              onBlur={(e) => (e.target.style.borderBottomColor = "#334155")}
              required
            />
          </div>

          {error && <p className="text-sm text-red-400">{error}</p>}

          <button
            type="submit"
            disabled={loading}
            className="w-full py-3 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim disabled:opacity-50 transition-colors active:scale-[0.98]"
          >
            {loading ? "Verbinden..." : "Anmelden"}
          </button>
        </form>

        <p className="text-[10px] text-on-surface-variant/50 text-center mt-8 font-label uppercase tracking-wider">
          Sovereign Intelligence Engine v0.1
        </p>
      </div>
    </div>
  );
}
