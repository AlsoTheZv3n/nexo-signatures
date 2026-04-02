import { useState, useEffect } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";

interface MeData { email: string; display_name: string | null; given_name: string | null; surname: string | null; job_title: string | null; department: string | null; phone: string | null; mobile: string | null; company: string | null; city: string | null; country: string | null; photo_url: string | null; custom_attrs: Record<string, string> | null; editable_fields: string[]; }

export function MyInfoPage() {
  const qc = useQueryClient();
  const { data: me, isLoading } = useQuery<MeData>({ queryKey: ["me"], queryFn: () => api.get("/me").then((r) => r.data) });
  const [phone, setPhone] = useState(""); const [mobile, setMobile] = useState(""); const [customAttrs, setCustomAttrs] = useState<Record<string, string>>({}); const [saved, setSaved] = useState(false);

  useEffect(() => { if (me) { setPhone(me.phone || ""); setMobile(me.mobile || ""); setCustomAttrs(me.custom_attrs || {}); } }, [me]);

  const updateMut = useMutation({ mutationFn: (d: { phone: string; mobile: string; custom_attrs: Record<string, string> }) => api.put("/me", d), onSuccess: () => { qc.invalidateQueries({ queryKey: ["me"] }); setSaved(true); setTimeout(() => setSaved(false), 3000); } });
  const isEditable = (f: string) => me?.editable_fields.includes(f) ?? false;

  if (isLoading) return <p className="text-on-surface-variant">Laden...</p>;
  if (!me) return <p className="text-on-surface-variant">Nicht gefunden.</p>;

  return (
    <div>
      <header className="mb-10 border-l-2 border-primary pl-8">
        <div className="flex items-center gap-2 text-primary font-label text-xs font-bold uppercase tracking-[0.2em] mb-3"><span className="w-2 h-2 bg-primary rounded-full animate-pulse" />Identity Profile</div>
        <h2 className="text-4xl font-bold tracking-tighter text-on-surface font-headline">Mein Profil</h2>
        <p className="text-on-surface-variant mt-2 text-sm">Kontaktdaten für Ihre E-Mail-Signatur.</p>
      </header>

      <div className="bg-surface-container/50 backdrop-blur-sm p-10 max-w-2xl" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
        {/* Read-only */}
        <div className="grid grid-cols-2 gap-6 mb-8">
          {[["Vorname", me.given_name], ["Nachname", me.surname], ["E-Mail", me.email], ["Titel", me.job_title], ["Abteilung", me.department], ["Firma", me.company], ["Stadt", me.city], ["Land", me.country]].map(([l, v]) => (
            <div key={l as string}><p className="text-[10px] text-on-surface-variant font-label uppercase tracking-widest mb-1">{l}</p><p className="text-sm text-on-surface">{(v as string) || "—"}</p></div>
          ))}
        </div>

        <div className="pt-6 space-y-5" style={{ borderTop: "1px solid rgba(51,65,85,0.3)" }}>
          <h3 className="text-[10px] uppercase tracking-[0.3em] font-bold text-primary font-label">Bearbeitbare Felder</h3>

          {isEditable("phone") && (<div><label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">Telefon</label><input type="text" value={phone} onChange={(e) => setPhone(e.target.value)} className="w-full px-0 py-3 bg-transparent text-on-surface text-sm outline-none" style={{ borderBottom: "2px solid #334155" }} /></div>)}
          {isEditable("mobile") && (<div><label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">Mobile</label><input type="text" value={mobile} onChange={(e) => setMobile(e.target.value)} className="w-full px-0 py-3 bg-transparent text-on-surface text-sm outline-none" style={{ borderBottom: "2px solid #334155" }} /></div>)}

          {me.editable_fields.filter((f) => f.startsWith("custom_")).map((f) => {
            const k = f.replace("custom_", "");
            return (<div key={f}><label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">{k}</label><input type="text" value={customAttrs[k] || ""} onChange={(e) => setCustomAttrs((p) => ({ ...p, [k]: e.target.value }))} className="w-full px-0 py-3 bg-transparent text-on-surface text-sm outline-none" style={{ borderBottom: "2px solid #334155" }} /></div>);
          })}

          <div className="flex items-center gap-4 pt-4">
            <button onClick={() => updateMut.mutate({ phone, mobile, custom_attrs: customAttrs })} disabled={updateMut.isPending} className="px-6 py-3 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim disabled:opacity-50 transition-colors">
              {updateMut.isPending ? "Speichern..." : "Commit Changes"}
            </button>
            {saved && <span className="text-xs text-emerald-400 font-label uppercase tracking-widest">Gespeichert</span>}
          </div>
        </div>
      </div>
    </div>
  );
}
