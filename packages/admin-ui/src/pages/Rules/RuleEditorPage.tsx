import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useCreateRule, useUpdateRule, useSignatures } from "@/hooks/useApi";

type Step = 1 | 2 | 3 | 4 | 5;
const STEPS: Record<Step, string> = { 1: "Absender", 2: "Empfänger", 3: "Keywords", 4: "Scheduler", 5: "Logik" };

export function RuleEditorPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const isEdit = !!id;
  const { data: signatures } = useSignatures();
  const createMutation = useCreateRule();
  const updateMutation = useUpdateRule(id ?? "");
  const [step, setStep] = useState<Step>(1);
  const [form, setForm] = useState({ name: "", priority: 0, is_active: true, sender_scope: "all", sender_ids: [] as string[], sender_groups: [] as string[], recipient_scope: "all", recipient_domains: [] as string[], keywords_include: [] as string[], keywords_exclude: [] as string[], scheduler_start: "", scheduler_end: "", signature_id: "", mode: "both" });

  function upd<K extends keyof typeof form>(k: K, v: (typeof form)[K]) { setForm((p) => ({ ...p, [k]: v })); }

  async function handleSave() {
    const data = { ...form, sender_ids: form.sender_ids.length ? form.sender_ids : null, sender_groups: form.sender_groups.length ? form.sender_groups : null, recipient_domains: form.recipient_domains.length ? form.recipient_domains : null, keywords_include: form.keywords_include.length ? form.keywords_include : null, keywords_exclude: form.keywords_exclude.length ? form.keywords_exclude : null, scheduler_start: form.scheduler_start || null, scheduler_end: form.scheduler_end || null };
    if (isEdit) await updateMutation.mutateAsync(data); else await createMutation.mutateAsync(data);
    navigate("/rules");
  }

  const inputCls = "w-full px-0 py-3 bg-transparent text-on-surface text-sm outline-none placeholder:text-on-surface-variant/40";
  const inputStyle = { borderBottom: "2px solid #334155" };

  return (
    <div>
      <header className="mb-12 border-l-2 border-primary pl-8">
        <div className="flex items-center gap-2 text-primary font-label text-xs font-bold uppercase tracking-[0.2em] mb-4">
          <span className="w-2 h-2 bg-primary rounded-full animate-pulse" />Rule Configuration
        </div>
        <h2 className="text-4xl font-bold tracking-tighter text-on-surface font-headline">{isEdit ? "Regel bearbeiten" : "Neue Regel"}</h2>
      </header>

      {/* Step nav */}
      <div className="flex gap-1 mb-10">
        {([1, 2, 3, 4, 5] as Step[]).map((s) => (
          <button key={s} onClick={() => setStep(s)} className={`flex-1 py-3 font-label text-xs uppercase tracking-widest transition-colors rounded-sm ${step === s ? "bg-primary text-surface font-bold" : "bg-surface-container-high/30 text-on-surface-variant hover:bg-surface-container-high/50"}`}>
            {s}. {STEPS[s]}
          </button>
        ))}
      </div>

      <div className="bg-surface-container/50 backdrop-blur-sm p-10" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
        {step === 1 && (
          <div className="space-y-6 max-w-2xl">
            <div>
              <label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">Regel-Name</label>
              <input type="text" value={form.name} onChange={(e) => upd("name", e.target.value)} placeholder="z.B. Externe Mails - Verkauf" className={inputCls} style={inputStyle} onFocus={(e) => (e.target.style.borderBottomColor = "#60a5fa")} onBlur={(e) => (e.target.style.borderBottomColor = "#334155")} />
            </div>
            <div>
              <label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-3 font-label">Absender-Bereich</label>
              {["all", "specific"].map((s) => (
                <label key={s} className="flex items-center gap-3 cursor-pointer py-2">
                  <input type="radio" name="ss" value={s} checked={form.sender_scope === s} onChange={(e) => upd("sender_scope", e.target.value)} className="accent-primary" />
                  <span className="text-sm text-on-surface">{s === "all" ? "Alle Benutzer" : "Bestimmte Benutzer / Gruppen"}</span>
                </label>
              ))}
            </div>
            {form.sender_scope === "specific" && (
              <div>
                <label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">Benutzer-IDs</label>
                <input type="text" value={form.sender_ids.join(", ")} onChange={(e) => upd("sender_ids", e.target.value.split(",").map((s) => s.trim()).filter(Boolean))} placeholder="user1@firma.ch, user2@firma.ch" className={inputCls} style={inputStyle} />
              </div>
            )}
          </div>
        )}
        {step === 2 && (
          <div className="space-y-6 max-w-2xl">
            <div>
              <label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-3 font-label">Empfänger-Bereich</label>
              {[{ v: "all", l: "Alle Empfänger" }, { v: "internal", l: "Nur intern" }, { v: "external", l: "Nur extern" }].map((o) => (
                <label key={o.v} className="flex items-center gap-3 cursor-pointer py-2">
                  <input type="radio" name="rs" value={o.v} checked={form.recipient_scope === o.v} onChange={(e) => upd("recipient_scope", e.target.value)} className="accent-primary" />
                  <span className="text-sm text-on-surface">{o.l}</span>
                </label>
              ))}
            </div>
            <div>
              <label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">Domains (optional)</label>
              <input type="text" value={form.recipient_domains.join(", ")} onChange={(e) => upd("recipient_domains", e.target.value.split(",").map((s) => s.trim()).filter(Boolean))} placeholder="gmail.com, partner.ch" className={inputCls} style={inputStyle} />
            </div>
          </div>
        )}
        {step === 3 && (
          <div className="space-y-6 max-w-2xl">
            <p className="text-sm text-on-surface-variant">Keywords werden nur im Cloud-Modus geprüft.</p>
            <div>
              <label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">Enthält</label>
              <input type="text" value={form.keywords_include.join(", ")} onChange={(e) => upd("keywords_include", e.target.value.split(",").map((s) => s.trim()).filter(Boolean))} placeholder="Angebot, Offerte" className={inputCls} style={inputStyle} />
            </div>
            <div>
              <label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">Enthält nicht</label>
              <input type="text" value={form.keywords_exclude.join(", ")} onChange={(e) => upd("keywords_exclude", e.target.value.split(",").map((s) => s.trim()).filter(Boolean))} placeholder="Vertraulich, Intern" className={inputCls} style={inputStyle} />
            </div>
          </div>
        )}
        {step === 4 && (
          <div className="space-y-6 max-w-2xl">
            <p className="text-sm text-on-surface-variant">Leer = Regel ist immer aktiv.</p>
            <div className="grid grid-cols-2 gap-8">
              <div>
                <label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">Aktiv ab</label>
                <input type="datetime-local" value={form.scheduler_start} onChange={(e) => upd("scheduler_start", e.target.value)} className="w-full px-3 py-3 bg-surface-container-high/30 text-on-surface text-sm outline-none rounded-sm" style={{ border: "1px solid rgba(51,65,85,0.3)" }} />
              </div>
              <div>
                <label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">Aktiv bis</label>
                <input type="datetime-local" value={form.scheduler_end} onChange={(e) => upd("scheduler_end", e.target.value)} className="w-full px-3 py-3 bg-surface-container-high/30 text-on-surface text-sm outline-none rounded-sm" style={{ border: "1px solid rgba(51,65,85,0.3)" }} />
              </div>
            </div>
          </div>
        )}
        {step === 5 && (
          <div className="space-y-6 max-w-2xl">
            <div>
              <label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">Signatur</label>
              <select value={form.signature_id} onChange={(e) => upd("signature_id", e.target.value)} className="w-full px-3 py-3 bg-surface-container-high/30 text-on-surface text-sm outline-none rounded-sm" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
                <option value="">Auswählen...</option>
                {signatures?.map((s: { id: string; name: string }) => <option key={s.id} value={s.id}>{s.name}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-3 font-label">Modus</label>
              <div className="flex gap-6">
                {[{ v: "both", l: "Cloud + Outlook" }, { v: "cloud", l: "Cloud" }, { v: "outlook", l: "Outlook" }].map((o) => (
                  <label key={o.v} className="flex items-center gap-2 cursor-pointer">
                    <input type="radio" name="mode" value={o.v} checked={form.mode === o.v} onChange={(e) => upd("mode", e.target.value)} className="accent-primary" />
                    <span className="text-sm text-on-surface">{o.l}</span>
                  </label>
                ))}
              </div>
            </div>
            <div>
              <label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">Priorität</label>
              <input type="number" value={form.priority} onChange={(e) => upd("priority", parseInt(e.target.value) || 0)} min={0} className="w-32 px-3 py-3 bg-surface-container-high/30 text-on-surface text-sm outline-none rounded-sm" style={{ border: "1px solid rgba(51,65,85,0.3)" }} />
            </div>
            <label className="flex items-center gap-3 cursor-pointer">
              <input type="checkbox" checked={form.is_active} onChange={(e) => upd("is_active", e.target.checked)} className="accent-primary" />
              <span className="text-sm text-on-surface">Regel ist aktiv</span>
            </label>
          </div>
        )}

        <div className="flex justify-between mt-10 pt-6" style={{ borderTop: "1px solid rgba(51,65,85,0.3)" }}>
          <button onClick={() => step > 1 ? setStep((step - 1) as Step) : navigate("/rules")} className="px-5 py-2.5 text-on-surface-variant rounded-sm font-label text-xs uppercase tracking-widest hover:bg-surface-container-high/50 transition-colors" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
            {step === 1 ? "Abbrechen" : "Zurück"}
          </button>
          {step < 5 ? (
            <button onClick={() => setStep((step + 1) as Step)} className="px-6 py-2.5 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim transition-colors">Weiter</button>
          ) : (
            <button onClick={handleSave} disabled={!form.name || !form.signature_id} className="px-6 py-2.5 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim disabled:opacity-50 transition-colors">Commit Rule</button>
          )}
        </div>
      </div>
    </div>
  );
}
