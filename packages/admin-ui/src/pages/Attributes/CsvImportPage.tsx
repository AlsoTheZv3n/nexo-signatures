import { useState, useRef } from "react";
import { api } from "@/lib/api";

export function CsvImportPage() {
  const fileInput = useRef<HTMLInputElement>(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState<string | null>(null);

  async function handleExport() {
    const r = await api.get("/attributes/export", { responseType: "blob" });
    const url = window.URL.createObjectURL(new Blob([r.data]));
    const a = document.createElement("a"); a.href = url; a.download = "nexo-attributes.csv"; a.click();
    window.URL.revokeObjectURL(url);
  }

  async function handleImport() {
    const file = fileInput.current?.files?.[0]; if (!file) return;
    setUploading(true); setResult(null);
    const fd = new FormData(); fd.append("file", file);
    try { const r = await api.post("/attributes/import", fd, { headers: { "Content-Type": "multipart/form-data" } }); setResult(`Import: ${r.data.imported ?? 0} Benutzer aktualisiert.`); }
    catch { setResult("Import fehlgeschlagen."); }
    finally { setUploading(false); }
  }

  return (
    <div>
      <header className="mb-12 border-l-2 border-primary pl-8">
        <div className="flex items-center gap-2 text-primary font-label text-xs font-bold uppercase tracking-[0.2em] mb-4"><span className="w-2 h-2 bg-primary rounded-full animate-pulse" />Data Transfer</div>
        <h2 className="text-4xl font-bold tracking-tighter text-on-surface font-headline">CSV Import / Export</h2>
      </header>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-3xl">
        <div className="bg-surface-container/50 backdrop-blur-sm p-8" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
          <h3 className="text-[10px] uppercase tracking-[0.3em] font-bold text-primary font-label mb-4">Export</h3>
          <p className="text-sm text-on-surface-variant mb-6">Alle Benutzer-Attribute herunterladen.</p>
          <button onClick={handleExport} className="px-6 py-3 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim transition-colors">Download CSV</button>
        </div>
        <div className="bg-surface-container/50 backdrop-blur-sm p-8" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
          <h3 className="text-[10px] uppercase tracking-[0.3em] font-bold text-primary font-label mb-4">Import</h3>
          <p className="text-sm text-on-surface-variant mb-4">CSV-Datei hochladen.</p>
          <input ref={fileInput} type="file" accept=".csv" className="block w-full text-sm text-on-surface-variant mb-4 file:mr-3 file:py-2 file:px-4 file:rounded-sm file:border-0 file:text-xs file:font-label file:uppercase file:tracking-widest file:bg-surface-container-high file:text-on-surface hover:file:bg-surface-container-highest" />
          <button onClick={handleImport} disabled={uploading} className="px-6 py-3 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim disabled:opacity-50 transition-colors">{uploading ? "Importieren..." : "Upload CSV"}</button>
          {result && <p className="mt-4 text-sm text-on-surface-variant">{result}</p>}
        </div>
      </div>
    </div>
  );
}
