import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";

interface CustomAttr { id: string; key: string; label: string; editable_by_user: boolean; }

export function CustomAttributesPage() {
  const qc = useQueryClient();
  const { data: attrs, isLoading } = useQuery<CustomAttr[]>({ queryKey: ["custom-attributes"], queryFn: () => api.get("/attributes/custom").then((r) => r.data) });
  const [newKey, setNewKey] = useState(""); const [newLabel, setNewLabel] = useState(""); const [newEditable, setNewEditable] = useState(false);
  const createMut = useMutation({ mutationFn: (d: { key: string; label: string; editable_by_user: boolean }) => api.post("/attributes/custom", d), onSuccess: () => { qc.invalidateQueries({ queryKey: ["custom-attributes"] }); setNewKey(""); setNewLabel(""); setNewEditable(false); } });
  const delMut = useMutation({ mutationFn: (id: string) => api.delete(`/attributes/custom/${id}`), onSuccess: () => qc.invalidateQueries({ queryKey: ["custom-attributes"] }) });

  return (
    <div>
      <header className="mb-12 border-l-2 border-primary pl-8">
        <div className="flex items-center gap-2 text-primary font-label text-xs font-bold uppercase tracking-[0.2em] mb-4"><span className="w-2 h-2 bg-primary rounded-full animate-pulse" />Custom Schema</div>
        <h2 className="text-4xl font-bold tracking-tighter text-on-surface font-headline">Custom Attribute</h2>
        <p className="text-on-surface-variant mt-2">Zusätzliche Felder als {"{{custom_KEY}}"} in Templates.</p>
      </header>

      <div className="bg-surface-container/50 backdrop-blur-sm p-8 mb-8 max-w-2xl" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
        <h3 className="text-[10px] uppercase tracking-[0.3em] font-bold text-primary font-label mb-6">Neues Attribut</h3>
        <div className="grid grid-cols-2 gap-6">
          <div><label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">Key</label><input type="text" value={newKey} onChange={(e) => setNewKey(e.target.value)} placeholder="linkedinUrl" className="w-full px-0 py-3 bg-transparent text-on-surface text-sm outline-none placeholder:text-on-surface-variant/40" style={{ borderBottom: "2px solid #334155" }} /></div>
          <div><label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">Label</label><input type="text" value={newLabel} onChange={(e) => setNewLabel(e.target.value)} placeholder="LinkedIn URL" className="w-full px-0 py-3 bg-transparent text-on-surface text-sm outline-none placeholder:text-on-surface-variant/40" style={{ borderBottom: "2px solid #334155" }} /></div>
        </div>
        <label className="flex items-center gap-3 cursor-pointer mt-4"><input type="checkbox" checked={newEditable} onChange={(e) => setNewEditable(e.target.checked)} className="accent-primary" /><span className="text-sm text-on-surface">User darf bearbeiten</span></label>
        <button onClick={() => createMut.mutate({ key: newKey, label: newLabel, editable_by_user: newEditable })} disabled={!newKey || !newLabel} className="mt-6 px-6 py-3 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim disabled:opacity-50 transition-colors">Erstellen</button>
      </div>

      {isLoading ? <p className="text-on-surface-variant">Laden...</p> : !attrs?.length ? <p className="text-on-surface-variant text-sm">Noch keine Custom Attribute.</p> : (
        <div className="bg-surface-container/50 backdrop-blur-sm overflow-hidden max-w-2xl" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
          <table className="w-full text-sm">
            <thead><tr className="bg-surface-container-high/30">
              {["Key", "Label", "User Edit", ""].map((h) => <th key={h} className="text-left px-4 py-4 text-[10px] font-label font-bold text-on-surface-variant uppercase tracking-[0.2em]">{h}</th>)}
            </tr></thead>
            <tbody>{attrs.map((a) => (
              <tr key={a.id} className="hover:bg-surface-container-high/20 transition-colors">
                <td className="px-4 py-3 font-mono text-primary text-xs">{"{{custom_" + a.key + "}}"}</td>
                <td className="px-4 py-3 text-on-surface">{a.label}</td>
                <td className="px-4 py-3 text-on-surface-variant">{a.editable_by_user ? "Ja" : "Nein"}</td>
                <td className="px-4 py-3 text-right"><button onClick={() => { if (confirm(`"${a.label}" löschen?`)) delMut.mutate(a.id); }} className="text-xs text-red-400 hover:underline font-label uppercase tracking-widest">Del</button></td>
              </tr>
            ))}</tbody>
          </table>
        </div>
      )}
    </div>
  );
}
