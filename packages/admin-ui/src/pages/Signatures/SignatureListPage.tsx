import { Link } from "react-router-dom";
import { useSignatures, useDeleteSignature } from "@/hooks/useApi";
import { useState } from "react";

export function SignatureListPage() {
  const { data: signatures, isLoading } = useSignatures();
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const deleteMutation = useDeleteSignature(deletingId ?? "");

  function handleDelete(id: string, name: string) {
    if (!confirm(`Signatur "${name}" wirklich löschen?`)) return;
    setDeletingId(id);
    deleteMutation.mutate();
  }

  return (
    <div>
      <header className="mb-12 border-l-2 border-primary pl-8">
        <div className="flex items-center gap-2 text-primary font-label text-xs font-bold uppercase tracking-[0.2em] mb-4">
          <span className="w-2 h-2 bg-primary rounded-full animate-pulse" />
          Template Registry
        </div>
        <h2 className="text-5xl font-bold tracking-tighter text-on-surface font-headline mb-4">Signaturen</h2>
        <div className="flex items-center gap-4 mt-6">
          <Link to="/signatures/new" className="px-6 py-3 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim transition-colors">
            Neue Signatur
          </Link>
        </div>
      </header>

      {isLoading ? (
        <p className="text-on-surface-variant">Laden...</p>
      ) : signatures?.length === 0 ? (
        <div className="text-center py-20 bg-surface-container/50" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
          <p className="text-on-surface-variant mb-4">Noch keine Signaturen erstellt.</p>
          <Link to="/signatures/new" className="text-primary text-sm hover:underline">Erste Signatur erstellen</Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {signatures?.map((sig: { id: string; name: string; html_template: string; updated_at: string; created_by: string | null }) => (
            <div key={sig.id} className="bg-surface-container/50 backdrop-blur-sm overflow-hidden hover:bg-surface-container-high/30 transition-colors" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
              <div className="h-40 p-4 overflow-hidden bg-surface-container-high/20">
                <div className="text-xs transform scale-75 origin-top-left text-on-surface-variant" dangerouslySetInnerHTML={{ __html: sig.html_template || '<p class="text-on-surface-variant/30">Kein Template</p>' }} />
              </div>
              <div className="p-6">
                <h3 className="font-headline font-semibold text-on-surface">{sig.name}</h3>
                <p className="text-[10px] text-on-surface-variant font-mono mt-2">
                  {new Date(sig.updated_at).toLocaleDateString("de-CH")}
                </p>
                <div className="flex gap-3 mt-4">
                  <Link to={`/signatures/${sig.id}/edit`} className="flex-1 text-center px-3 py-2 text-xs font-label uppercase tracking-widest text-primary hover:bg-surface-container-high/50 rounded-sm transition-colors" style={{ border: "1px solid rgba(96,165,250,0.3)" }}>
                    Bearbeiten
                  </Link>
                  <button
                    onClick={() => handleDelete(sig.id, sig.name)}
                    className="px-3 py-2 text-xs font-label uppercase tracking-widest text-red-400 hover:bg-red-400/10 rounded-sm transition-colors"
                  >
                    Löschen
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
