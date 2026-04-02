import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";

interface SigPreview { label: string; signature_id: string; html: string; }

export function MySignaturesPage() {
  const { data: sigs, isLoading } = useQuery<SigPreview[]>({ queryKey: ["me", "signatures"], queryFn: () => api.get("/me/signatures").then((r) => r.data) });

  if (isLoading) return <p className="text-on-surface-variant">Laden...</p>;

  return (
    <div>
      <header className="mb-10 border-l-2 border-primary pl-8">
        <div className="flex items-center gap-2 text-primary font-label text-xs font-bold uppercase tracking-[0.2em] mb-3"><span className="w-2 h-2 bg-primary rounded-full animate-pulse" />Signature Preview</div>
        <h2 className="text-4xl font-bold tracking-tighter text-on-surface font-headline">Meine Signaturen</h2>
        <p className="text-on-surface-variant mt-2 text-sm">Vorschau Ihrer aktiven E-Mail-Signaturen (nur lesen).</p>
      </header>

      {!sigs?.length ? (
        <div className="text-center py-20 bg-surface-container/50" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
          <p className="text-on-surface-variant">Keine Signaturen konfiguriert.</p>
        </div>
      ) : (
        <div className="space-y-8">
          {sigs.map((s) => (
            <div key={s.signature_id} className="bg-surface-container/50 backdrop-blur-sm overflow-hidden" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
              <div className="px-8 py-4 bg-surface-container-high/30"><h3 className="text-[10px] uppercase tracking-[0.3em] font-bold text-primary font-label">{s.label}</h3></div>
              <div className="p-8 bg-white"><div dangerouslySetInnerHTML={{ __html: s.html }} /></div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
