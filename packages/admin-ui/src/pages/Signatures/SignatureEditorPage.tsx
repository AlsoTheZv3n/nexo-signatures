import { useState, useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useSignature, useCreateSignature, useUpdateSignature } from "@/hooks/useApi";

const PLACEHOLDERS = [
  { category: "Basis", items: ["{{firstName}}", "{{lastName}}", "{{displayName}}"] },
  { category: "Kontakt", items: ["{{email}}", "{{phone}}", "{{mobile}}"] },
  { category: "Firma", items: ["{{jobTitle}}", "{{department}}", "{{company}}"] },
  { category: "Adresse", items: ["{{street}}", "{{city}}", "{{country}}", "{{postalCode}}"] },
  { category: "Medien", items: ["{{photoUrl}}"] },
];

export function SignatureEditorPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const isEdit = !!id;
  const { data: existing } = useSignature(id ?? "");
  const createMutation = useCreateSignature();
  const updateMutation = useUpdateSignature(id ?? "");
  const [name, setName] = useState("");
  const [htmlTemplate, setHtmlTemplate] = useState("");

  useEffect(() => { if (existing) { setName(existing.name); setHtmlTemplate(existing.html_template); } }, [existing]);

  function insertPlaceholder(p: string) { setHtmlTemplate((prev) => prev + p); }

  async function handleSave() {
    const data = { name, html_template: htmlTemplate };
    if (isEdit) await updateMutation.mutateAsync(data);
    else await createMutation.mutateAsync(data);
    navigate("/signatures");
  }

  return (
    <div>
      <header className="mb-12 border-l-2 border-primary pl-8 flex items-start justify-between">
        <div>
          <div className="flex items-center gap-2 text-primary font-label text-xs font-bold uppercase tracking-[0.2em] mb-4">
            <span className="w-2 h-2 bg-primary rounded-full animate-pulse" />Template Editor
          </div>
          <h2 className="text-4xl font-bold tracking-tighter text-on-surface font-headline">{isEdit ? "Signatur bearbeiten" : "Neue Signatur"}</h2>
        </div>
        <div className="flex gap-3">
          <button onClick={() => navigate("/signatures")} className="px-5 py-2.5 text-on-surface-variant rounded-sm font-label text-xs uppercase tracking-widest hover:bg-surface-container-high/50 transition-colors" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>Abbrechen</button>
          <button onClick={handleSave} disabled={!name || createMutation.isPending || updateMutation.isPending} className="px-5 py-2.5 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim disabled:opacity-50 transition-colors">
            {createMutation.isPending || updateMutation.isPending ? "Speichern..." : "Commit Changes"}
          </button>
        </div>
      </header>

      <div className="grid grid-cols-12 gap-8">
        <div className="col-span-12 lg:col-span-8 space-y-6">
          <div>
            <label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">Template Name</label>
            <input type="text" value={name} onChange={(e) => setName(e.target.value)} placeholder="z.B. Standard-Signatur" className="w-full px-0 py-3 bg-transparent text-on-surface text-sm outline-none placeholder:text-on-surface-variant/40" style={{ borderBottom: "2px solid #334155" }} onFocus={(e) => (e.target.style.borderBottomColor = "#60a5fa")} onBlur={(e) => (e.target.style.borderBottomColor = "#334155")} />
          </div>
          <div>
            <label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">HTML Template</label>
            <textarea value={htmlTemplate} onChange={(e) => setHtmlTemplate(e.target.value)} rows={18} className="w-full px-4 py-4 bg-surface-container-high/30 text-on-surface text-sm font-mono outline-none resize-none" style={{ border: "1px solid rgba(51,65,85,0.3)" }} placeholder='<table><tr><td>{{firstName}} {{lastName}}</td></tr></table>' />
          </div>
          <div>
            <label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">Live Vorschau</label>
            <div className="bg-white p-6 min-h-[120px] rounded-sm">
              <div dangerouslySetInnerHTML={{ __html: htmlTemplate || '<p style="color:#94a3b8">Vorschau erscheint hier...</p>' }} />
            </div>
          </div>
        </div>

        <div className="col-span-12 lg:col-span-4">
          <div className="bg-surface-container/50 backdrop-blur-sm p-6 sticky top-8" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
            <h3 className="text-[10px] uppercase tracking-[0.3em] font-bold text-primary font-label mb-6">Platzhalter</h3>
            {PLACEHOLDERS.map((g) => (
              <div key={g.category} className="mb-6">
                <h4 className="text-[9px] font-label font-medium text-on-surface-variant uppercase tracking-widest mb-3">{g.category}</h4>
                <div className="flex flex-wrap gap-2">
                  {g.items.map((p) => (
                    <button key={p} onClick={() => insertPlaceholder(p)} className="px-2 py-1.5 text-[10px] bg-surface-container-high/50 text-primary rounded-sm font-mono hover:bg-primary/10 transition-colors">{p}</button>
                  ))}
                </div>
              </div>
            ))}
            <div className="pt-4" style={{ borderTop: "1px solid rgba(51,65,85,0.3)" }}>
              <button onClick={() => insertPlaceholder("{% if phone %}...{% endif %}")} className="w-full text-left px-2 py-1.5 text-[10px] bg-surface-container-high/50 text-on-surface-variant rounded-sm font-mono hover:bg-primary/10 transition-colors">{"{% if field %}...{% endif %}"}</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
