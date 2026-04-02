import { Link } from "react-router-dom";
import { useTenants } from "@/hooks/useApi";
import { useAuthStore } from "@/stores/auth";

export function TenantListPage() {
  const { data: tenants, isLoading } = useTenants();
  const setTenant = useAuthStore((s) => s.setTenant);
  const statusColors: Record<string, string> = { active: "text-emerald-400", pending: "text-amber-400", suspended: "text-red-400", deactivated: "text-on-surface-variant/50" };

  return (
    <div>
      <header className="mb-12 border-l-2 border-primary pl-8">
        <div className="flex items-center gap-2 text-primary font-label text-xs font-bold uppercase tracking-[0.2em] mb-4"><span className="w-2 h-2 bg-primary rounded-full animate-pulse" />Tenant Network</div>
        <h2 className="text-5xl font-bold tracking-tighter text-on-surface font-headline mb-4">Tenants</h2>
        <Link to="/tenants/new" className="inline-block mt-4 px-6 py-3 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim transition-colors">Neuer Tenant</Link>
      </header>

      {isLoading ? <p className="text-on-surface-variant">Laden...</p> : !tenants?.length ? (
        <div className="text-center py-20 bg-surface-container/50" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
          <p className="text-on-surface-variant">Keine Tenants. <Link to="/tenants/new" className="text-primary hover:underline">Onboarden</Link></p>
        </div>
      ) : (
        <div className="bg-surface-container/50 backdrop-blur-sm overflow-hidden" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
          <table className="w-full text-sm">
            <thead><tr className="bg-surface-container-high/30">
              {["Name", "Subdomain", "Modus", "Lizenzen", "Status", ""].map((h) => <th key={h} className="text-left px-6 py-4 text-[10px] font-label font-bold text-on-surface-variant uppercase tracking-[0.2em]">{h}</th>)}
            </tr></thead>
            <tbody>{tenants.map((t: { id: string; name: string; subdomain: string; mode: string; license_count: number; status: string }) => (
              <tr key={t.id} className="hover:bg-surface-container-high/20 transition-colors">
                <td className="px-6 py-4 font-medium text-on-surface">{t.name}</td>
                <td className="px-6 py-4 text-on-surface-variant font-mono text-xs">{t.subdomain}.smtp.nexo.ch</td>
                <td className="px-6 py-4 text-on-surface-variant capitalize">{t.mode}</td>
                <td className="px-6 py-4 text-on-surface-variant">{t.license_count}</td>
                <td className="px-6 py-4"><span className={`text-[10px] font-label uppercase tracking-widest ${statusColors[t.status] ?? "text-on-surface-variant"}`}>{t.status}</span></td>
                <td className="px-6 py-4 text-right"><button onClick={() => setTenant(t.id)} className="text-xs text-primary hover:underline font-label uppercase tracking-widest">Switch</button></td>
              </tr>
            ))}</tbody>
          </table>
        </div>
      )}
    </div>
  );
}
