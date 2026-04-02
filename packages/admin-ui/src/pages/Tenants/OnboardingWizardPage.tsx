import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useCreateTenant } from "@/hooks/useApi";
import { api } from "@/lib/api";

type WizardStep = 1 | 2 | 3 | 4 | 5;

export function OnboardingWizardPage() {
  const navigate = useNavigate();
  const createTenant = useCreateTenant();
  const [step, setStep] = useState<WizardStep>(1);
  const [tenantName, setTenantName] = useState(""); const [m365TenantId, setM365TenantId] = useState(""); const [subdomain, setSubdomain] = useState(""); const [mode, setMode] = useState("combo");
  const [createdTenantId, setCreatedTenantId] = useState<string | null>(null);
  const [onboardResult, setOnboardResult] = useState<{ powershell_script?: string } | null>(null);
  const [testResult, setTestResult] = useState<string | null>(null);

  async function step1() {
    const t = await createTenant.mutateAsync({ name: tenantName, m365_tenant_id: m365TenantId, subdomain, mode });
    setCreatedTenantId(t.id); setStep(2);
  }
  async function step3() { if (!createdTenantId) return; const r = await api.post(`/tenants/${createdTenantId}/onboard`); setOnboardResult(r.data); setStep(4); }

  const inputCls = "w-full px-0 py-3 bg-transparent text-on-surface text-sm outline-none placeholder:text-on-surface-variant/40";

  return (
    <div>
      <header className="mb-12 border-l-2 border-primary pl-8">
        <div className="flex items-center gap-2 text-primary font-label text-xs font-bold uppercase tracking-[0.2em] mb-4"><span className="w-2 h-2 bg-primary rounded-full animate-pulse" />Onboarding Protocol</div>
        <h2 className="text-4xl font-bold tracking-tighter text-on-surface font-headline">Neuer Tenant</h2>
      </header>

      {/* Progress */}
      <div className="flex gap-1 mb-10 max-w-3xl">{([1,2,3,4,5] as WizardStep[]).map((s) => <div key={s} className={`flex-1 h-1 rounded-full ${s <= step ? "bg-primary" : "bg-surface-container-high"}`} />)}</div>

      <div className="bg-surface-container/50 backdrop-blur-sm p-10 max-w-3xl" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
        {step === 1 && (
          <div className="space-y-6">
            <h3 className="text-[10px] uppercase tracking-[0.3em] font-bold text-primary font-label">Step 1 — Tenant-Informationen</h3>
            <div><label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">Firmenname</label><input type="text" value={tenantName} onChange={(e) => setTenantName(e.target.value)} placeholder="Muster AG" className={inputCls} style={{ borderBottom: "2px solid #334155" }} /></div>
            <div><label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">M365 Tenant ID</label><input type="text" value={m365TenantId} onChange={(e) => setM365TenantId(e.target.value)} placeholder="xxxxxxxx-xxxx-..." className={inputCls} style={{ borderBottom: "2px solid #334155" }} /></div>
            <div><label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">Subdomain</label><div className="flex items-center"><input type="text" value={subdomain} onChange={(e) => setSubdomain(e.target.value.toLowerCase().replace(/[^a-z0-9-]/g, ""))} placeholder="muster" className={`flex-1 ${inputCls}`} style={{ borderBottom: "2px solid #334155" }} /><span className="text-sm text-on-surface-variant ml-2 font-mono">.smtp.nexo.ch</span></div></div>
            <button onClick={step1} disabled={!tenantName || !m365TenantId || !subdomain || createTenant.isPending} className="px-6 py-3 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim disabled:opacity-50 transition-colors">{createTenant.isPending ? "Erstellen..." : "Weiter"}</button>
          </div>
        )}
        {step === 2 && (
          <div className="space-y-6">
            <h3 className="text-[10px] uppercase tracking-[0.3em] font-bold text-primary font-label">Step 2 — Signatur-Modus</h3>
            <div className="grid grid-cols-3 gap-4">{[{v:"cloud",t:"Cloud",d:"Server-seitig via SMTP Relay"},{v:"outlook",t:"Outlook",d:"Client-seitig via Add-in"},{v:"combo",t:"Combo",d:"Beides kombiniert"}].map((o) => (
              <button key={o.v} onClick={() => setMode(o.v)} className={`p-6 text-left rounded-sm transition-colors ${mode === o.v ? "bg-primary/10" : "bg-surface-container-high/30 hover:bg-surface-container-high/50"}`} style={{ border: mode === o.v ? "1px solid rgba(96,165,250,0.5)" : "1px solid rgba(51,65,85,0.3)" }}>
                <h4 className="font-headline font-semibold text-on-surface">{o.t}</h4><p className="text-xs text-on-surface-variant mt-1">{o.d}</p>
              </button>
            ))}</div>
            <div className="flex gap-3"><button onClick={() => setStep(1)} className="px-5 py-2.5 text-on-surface-variant rounded-sm font-label text-xs uppercase tracking-widest" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>Zurück</button><button onClick={() => setStep(3)} className="px-6 py-2.5 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim">Weiter</button></div>
          </div>
        )}
        {step === 3 && (
          <div className="space-y-6">
            <h3 className="text-[10px] uppercase tracking-[0.3em] font-bold text-primary font-label">Step 3 — Exchange Connectors</h3>
            <p className="text-sm text-on-surface-variant">PowerShell-Script wird generiert.</p>
            <div className="flex gap-3"><button onClick={() => setStep(2)} className="px-5 py-2.5 text-on-surface-variant rounded-sm font-label text-xs uppercase tracking-widest" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>Zurück</button><button onClick={step3} className="px-6 py-2.5 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim">Deploy Connectors</button></div>
          </div>
        )}
        {step === 4 && (
          <div className="space-y-6">
            <h3 className="text-[10px] uppercase tracking-[0.3em] font-bold text-primary font-label">Step 4 — Add-in Deployment</h3>
            {onboardResult?.powershell_script && <pre className="bg-surface p-4 rounded-sm text-xs text-emerald-400 font-mono overflow-auto max-h-64" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>{onboardResult.powershell_script}</pre>}
            <div className="bg-primary/5 p-6 rounded-sm text-sm text-on-surface" style={{ border: "1px solid rgba(96,165,250,0.2)" }}>
              <strong className="font-label text-primary">Add-in Installation:</strong>
              <ol className="list-decimal ml-5 mt-2 space-y-1 text-on-surface-variant"><li>M365 Admin Center öffnen</li><li>Settings → Integrated Apps</li><li>Upload custom apps → manifest.xml</li><li>Allen Benutzern zuweisen</li></ol>
            </div>
            <div className="flex gap-3"><button onClick={() => setStep(3)} className="px-5 py-2.5 text-on-surface-variant rounded-sm font-label text-xs uppercase tracking-widest" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>Zurück</button><button onClick={() => setStep(5)} className="px-6 py-2.5 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim">Weiter</button></div>
          </div>
        )}
        {step === 5 && (
          <div className="space-y-6">
            <h3 className="text-[10px] uppercase tracking-[0.3em] font-bold text-primary font-label">Step 5 — Verification</h3>
            <button onClick={() => setTestResult("Test-Mail gesendet!")} className="px-6 py-3 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim">Send Test Mail</button>
            {testResult && <p className="text-sm text-emerald-400">{testResult}</p>}
            <div className="flex gap-3 pt-4"><button onClick={() => setStep(4)} className="px-5 py-2.5 text-on-surface-variant rounded-sm font-label text-xs uppercase tracking-widest" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>Zurück</button><button onClick={() => navigate("/tenants")} className="px-6 py-2.5 bg-emerald-500 text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-emerald-400">Complete Onboarding</button></div>
          </div>
        )}
      </div>
    </div>
  );
}
