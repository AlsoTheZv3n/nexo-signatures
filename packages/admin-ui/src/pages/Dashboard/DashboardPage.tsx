import { Link } from "react-router-dom";
import { useSignatures, useRules, useTenants, useLicenseUsage } from "@/hooks/useApi";

function StatCard({ title, value, subtitle, to }: { title: string; value: string | number; subtitle?: string; to?: string }) {
  const content = (
    <div className="bg-surface-container/50 backdrop-blur-sm p-8 hover:bg-surface-container-high/30 transition-colors" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
      <p className="text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant font-label">{title}</p>
      <p className="text-4xl font-bold text-on-surface mt-3 font-headline tracking-tight">{value}</p>
      {subtitle && <p className="text-xs text-on-surface-variant mt-2 font-body">{subtitle}</p>}
    </div>
  );
  return to ? <Link to={to}>{content}</Link> : content;
}

export function DashboardPage() {
  const signatures = useSignatures();
  const rules = useRules();
  const tenants = useTenants();
  const licenseUsage = useLicenseUsage();

  return (
    <div>
      {/* Header */}
      <header className="mb-16 border-l-2 border-primary pl-8">
        <div className="flex items-center gap-2 text-primary font-label text-xs font-bold uppercase tracking-[0.2em] mb-4">
          <span className="w-2 h-2 bg-primary rounded-full animate-pulse" />
          Operational Summary
        </div>
        <h2 className="text-5xl font-bold tracking-tighter text-on-surface font-headline mb-4">Dashboard</h2>
        <p className="text-on-surface-variant max-w-2xl text-lg font-light leading-relaxed">
          Übersicht aller Tenants, Signaturen und Regeln im NEXO Signatures System.
        </p>
      </header>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
        <StatCard title="Tenants" value={tenants.data?.length ?? "—"} subtitle="Verwaltete Kunden" to="/tenants" />
        <StatCard title="Signaturen" value={signatures.data?.length ?? "—"} subtitle="Aktive Templates" to="/signatures" />
        <StatCard title="Regeln" value={rules.data?.length ?? "—"} subtitle="Aktive Zuweisungen" to="/rules" />
        <StatCard
          title="Lizenzen"
          value={licenseUsage.data ? `${licenseUsage.data.used_count}/${licenseUsage.data.user_limit}` : "—"}
          subtitle={licenseUsage.data ? `${licenseUsage.data.usage_percent}% verwendet` : undefined}
          to="/licenses"
        />
      </div>

      {/* Quick actions */}
      <div className="flex gap-4 mb-12">
        <Link to="/signatures/new" className="px-6 py-3 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim transition-colors">
          Neue Signatur
        </Link>
        <Link to="/rules/new" className="px-6 py-3 text-primary rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-surface-container-high/50 transition-colors" style={{ border: "1px solid rgba(96,165,250,0.3)" }}>
          Neue Regel
        </Link>
      </div>

      {/* Content grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="bg-surface-container/50 backdrop-blur-sm p-8" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
          <div className="flex items-center justify-between mb-6 pb-4" style={{ borderBottom: "1px solid rgba(51,65,85,0.3)" }}>
            <h3 className="text-[10px] uppercase tracking-[0.3em] font-bold text-primary font-label">Letzte Signaturen</h3>
          </div>
          {signatures.isLoading ? (
            <p className="text-sm text-on-surface-variant">Laden...</p>
          ) : signatures.data?.length === 0 ? (
            <p className="text-sm text-on-surface-variant">Keine Signaturen. <Link to="/signatures/new" className="text-primary hover:underline">Erstellen</Link></p>
          ) : (
            <ul className="space-y-4">
              {signatures.data?.slice(0, 5).map((sig: { id: string; name: string; updated_at: string }) => (
                <li key={sig.id} className="flex items-center justify-between">
                  <Link to={`/signatures/${sig.id}/edit`} className="text-sm text-on-surface hover:text-primary transition-colors">{sig.name}</Link>
                  <span className="text-[10px] text-on-surface-variant font-mono">{new Date(sig.updated_at).toLocaleDateString("de-CH")}</span>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="bg-surface-container/50 backdrop-blur-sm p-8" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
          <div className="flex items-center justify-between mb-6 pb-4" style={{ borderBottom: "1px solid rgba(51,65,85,0.3)" }}>
            <h3 className="text-[10px] uppercase tracking-[0.3em] font-bold text-primary font-label">Aktive Regeln</h3>
          </div>
          {rules.isLoading ? (
            <p className="text-sm text-on-surface-variant">Laden...</p>
          ) : rules.data?.length === 0 ? (
            <p className="text-sm text-on-surface-variant">Keine Regeln. <Link to="/rules/new" className="text-primary hover:underline">Erstellen</Link></p>
          ) : (
            <ul className="space-y-4">
              {rules.data?.slice(0, 5).map((rule: { id: string; name: string; is_active: boolean; priority: number }) => (
                <li key={rule.id} className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <span className={`w-2 h-2 rounded-full ${rule.is_active ? "bg-emerald-400" : "bg-on-surface-variant/30"}`} />
                    <Link to={`/rules/${rule.id}/edit`} className="text-sm text-on-surface hover:text-primary transition-colors">{rule.name}</Link>
                  </div>
                  <span className="text-[10px] text-on-surface-variant font-mono">P{rule.priority}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  );
}
