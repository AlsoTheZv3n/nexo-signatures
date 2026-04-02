import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";

interface UserAttribute { id: string; user_id: string; email: string; display_name: string | null; given_name: string | null; surname: string | null; job_title: string | null; department: string | null; phone: string | null; mobile: string | null; company: string | null; city: string | null; overridden: boolean; last_synced_at: string | null; }

export function AttributeManagerPage() {
  const [search, setSearch] = useState("");
  const { data: users, isLoading } = useQuery<UserAttribute[]>({ queryKey: ["attributes"], queryFn: () => api.get("/attributes").then((r) => r.data) });
  const filtered = users?.filter((u) => !search || [u.display_name, u.email, u.job_title].some((f) => f?.toLowerCase().includes(search.toLowerCase())));

  return (
    <div>
      <header className="mb-12 border-l-2 border-primary pl-8">
        <div className="flex items-center gap-2 text-primary font-label text-xs font-bold uppercase tracking-[0.2em] mb-4">
          <span className="w-2 h-2 bg-primary rounded-full animate-pulse" />Identity Matrix
        </div>
        <h2 className="text-5xl font-bold tracking-tighter text-on-surface font-headline mb-4">Attribute</h2>
        <div className="flex gap-4 mt-6">
          <button onClick={() => api.post("/attributes/sync").then(() => alert("Sync gestartet."))} className="px-6 py-3 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim transition-colors">Entra Sync</button>
          <Link to="/attributes/custom" className="px-6 py-3 text-on-surface-variant rounded-sm font-label text-xs uppercase tracking-widest hover:bg-surface-container-high/50 transition-colors" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>Custom Attrs</Link>
          <Link to="/attributes/import" className="px-6 py-3 text-on-surface-variant rounded-sm font-label text-xs uppercase tracking-widest hover:bg-surface-container-high/50 transition-colors" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>CSV</Link>
        </div>
      </header>

      <div className="mb-6">
        <input type="text" value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Suchen..." className="w-full max-w-lg px-0 py-3 bg-transparent text-on-surface text-sm outline-none placeholder:text-on-surface-variant/40" style={{ borderBottom: "2px solid #334155" }} onFocus={(e) => (e.target.style.borderBottomColor = "#60a5fa")} onBlur={(e) => (e.target.style.borderBottomColor = "#334155")} />
      </div>

      {isLoading ? <p className="text-on-surface-variant">Laden...</p> : !filtered?.length ? (
        <div className="text-center py-20 bg-surface-container/50" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
          <p className="text-on-surface-variant">Keine Benutzer. Starten Sie einen Entra Sync.</p>
        </div>
      ) : (
        <div className="bg-surface-container/50 backdrop-blur-sm overflow-auto" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-surface-container-high/30">
                {["Name", "Email", "Titel", "Abteilung", "Telefon", "Stadt", "Status"].map((h) => (
                  <th key={h} className="text-left px-4 py-4 text-[10px] font-label font-bold text-on-surface-variant uppercase tracking-[0.2em]">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {filtered.map((u) => (
                <tr key={u.id} className="hover:bg-surface-container-high/20 transition-colors">
                  <td className="px-4 py-3 font-medium text-on-surface">{u.display_name || "—"}</td>
                  <td className="px-4 py-3 text-on-surface-variant font-mono text-xs">{u.email}</td>
                  <td className="px-4 py-3 text-on-surface-variant">{u.job_title || "—"}</td>
                  <td className="px-4 py-3 text-on-surface-variant">{u.department || "—"}</td>
                  <td className="px-4 py-3 text-on-surface-variant">{u.phone || "—"}</td>
                  <td className="px-4 py-3 text-on-surface-variant">{u.city || "—"}</td>
                  <td className="px-4 py-3">{u.overridden && <span className="text-[10px] text-amber-400 font-label uppercase tracking-widest">Modified</span>}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
