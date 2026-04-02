import { useLicenses, useLicenseUsage } from "@/hooks/useApi";

export function LicenseManagerPage() {
  const { data: licenses, isLoading } = useLicenses();
  const { data: usage } = useLicenseUsage();

  return (
    <div>
      <header className="mb-12 border-l-2 border-primary pl-8">
        <div className="flex items-center gap-2 text-primary font-label text-xs font-bold uppercase tracking-[0.2em] mb-4"><span className="w-2 h-2 bg-primary rounded-full animate-pulse" />System Tier</div>
        <h2 className="text-5xl font-bold tracking-tighter text-on-surface font-headline">Lizenzen</h2>
      </header>

      {usage && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-12">
          <div className="bg-surface-container/50 backdrop-blur-sm p-10" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
            <h3 className="text-[10px] uppercase tracking-[0.3em] font-bold text-primary font-label mb-6">Aktuelle Nutzung</h3>
            <div className="space-y-4">
              <div className="flex justify-between"><span className="text-sm text-on-surface-variant">Plan</span><span className="text-sm font-medium text-on-surface capitalize">{usage.plan}</span></div>
              <div className="flex justify-between"><span className="text-sm text-on-surface-variant">Verwendet</span><span className="text-sm font-medium text-on-surface">{usage.used_count} / {usage.user_limit}</span></div>
              <div>
                <div className="w-full bg-surface-container-high rounded-sm h-2"><div className={`h-2 rounded-sm transition-all ${usage.usage_percent > 90 ? "bg-red-400" : usage.usage_percent > 70 ? "bg-amber-400" : "bg-emerald-400"}`} style={{ width: `${Math.min(usage.usage_percent, 100)}%` }} /></div>
                <p className="text-[10px] text-on-surface-variant mt-2 font-mono">{usage.usage_percent}% capacity</p>
              </div>
              {usage.valid_until && <div className="flex justify-between"><span className="text-sm text-on-surface-variant">Gültig bis</span><span className="text-sm font-medium text-on-surface">{new Date(usage.valid_until).toLocaleDateString("de-CH")}</span></div>}
            </div>
          </div>

          <div className="bg-primary/5 backdrop-blur-sm p-10 flex flex-col items-center justify-center text-center" style={{ border: "1px solid rgba(96,165,250,0.2)" }}>
            <p className="text-[10px] uppercase tracking-[0.3em] font-bold text-primary font-label mb-3">System Tier</p>
            <h3 className="text-4xl font-headline font-bold text-on-surface uppercase tracking-wider">{usage.plan}</h3>
            <p className="text-xs text-on-surface-variant mt-2">Global Access Node</p>
            <a href="mailto:sales@nexo.ch" className="mt-6 px-6 py-3 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim transition-colors">Expand License</a>
          </div>
        </div>
      )}

      {isLoading ? <p className="text-on-surface-variant">Laden...</p> : !licenses?.length ? (
        <div className="text-center py-20 bg-surface-container/50" style={{ border: "1px solid rgba(51,65,85,0.3)" }}><p className="text-on-surface-variant">Keine Lizenzen konfiguriert.</p></div>
      ) : (
        <div className="bg-surface-container/50 backdrop-blur-sm overflow-hidden max-w-3xl" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
          <table className="w-full text-sm">
            <thead><tr className="bg-surface-container-high/30">
              {["Plan", "Limit", "Verwendet", "Gültig bis"].map((h) => <th key={h} className="text-left px-6 py-4 text-[10px] font-label font-bold text-on-surface-variant uppercase tracking-[0.2em]">{h}</th>)}
            </tr></thead>
            <tbody>{licenses.map((l: { id: string; plan: string; user_limit: number; used_count: number; valid_until: string | null }) => (
              <tr key={l.id} className="hover:bg-surface-container-high/20 transition-colors">
                <td className="px-6 py-4 font-medium text-on-surface capitalize">{l.plan}</td>
                <td className="px-6 py-4 text-on-surface-variant">{l.user_limit}</td>
                <td className="px-6 py-4 text-on-surface-variant">{l.used_count}</td>
                <td className="px-6 py-4 text-on-surface-variant">{l.valid_until ? new Date(l.valid_until).toLocaleDateString("de-CH") : "Unbegrenzt"}</td>
              </tr>
            ))}</tbody>
          </table>
        </div>
      )}
    </div>
  );
}
