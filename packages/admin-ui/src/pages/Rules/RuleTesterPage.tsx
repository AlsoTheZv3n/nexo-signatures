import { useState } from "react";
import { useTestRule } from "@/hooks/useApi";

export function RuleTesterPage() {
  const [senderEmail, setSenderEmail] = useState("");
  const [recipientEmail, setRecipientEmail] = useState("");
  const testMutation = useTestRule();

  return (
    <div>
      <header className="mb-12 border-l-2 border-primary pl-8">
        <div className="flex items-center gap-2 text-primary font-label text-xs font-bold uppercase tracking-[0.2em] mb-4">
          <span className="w-2 h-2 bg-primary rounded-full animate-pulse" />Simulation Engine
        </div>
        <h2 className="text-4xl font-bold tracking-tighter text-on-surface font-headline">Rule Tester</h2>
        <p className="text-on-surface-variant mt-2">Welche Signatur erhält ein bestimmter Benutzer?</p>
      </header>

      <div className="bg-surface-container/50 backdrop-blur-sm p-10 max-w-2xl" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
        <div className="space-y-6">
          <div>
            <label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">Absender</label>
            <input type="email" value={senderEmail} onChange={(e) => setSenderEmail(e.target.value)} placeholder="sender@firma.ch" className="w-full px-0 py-3 bg-transparent text-on-surface text-sm outline-none placeholder:text-on-surface-variant/40" style={{ borderBottom: "2px solid #334155" }} onFocus={(e) => (e.target.style.borderBottomColor = "#60a5fa")} onBlur={(e) => (e.target.style.borderBottomColor = "#334155")} />
          </div>
          <div>
            <label className="block text-[10px] uppercase tracking-[0.2em] font-bold text-on-surface-variant mb-2 font-label">Empfänger</label>
            <input type="email" value={recipientEmail} onChange={(e) => setRecipientEmail(e.target.value)} placeholder="empfaenger@extern.com" className="w-full px-0 py-3 bg-transparent text-on-surface text-sm outline-none placeholder:text-on-surface-variant/40" style={{ borderBottom: "2px solid #334155" }} onFocus={(e) => (e.target.style.borderBottomColor = "#60a5fa")} onBlur={(e) => (e.target.style.borderBottomColor = "#334155")} />
          </div>
          <button onClick={() => testMutation.mutate({ sender_email: senderEmail, recipients: [recipientEmail], message_type: "new" })} disabled={!senderEmail || !recipientEmail || testMutation.isPending} className="px-6 py-3 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim disabled:opacity-50 transition-colors">
            {testMutation.isPending ? "Analysieren..." : "Execute Test"}
          </button>
        </div>

        {testMutation.data && (
          <div className="mt-8 p-6 bg-surface-container-high/30" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
            <h3 className="text-[10px] uppercase tracking-[0.3em] font-bold text-primary font-label mb-4">Ergebnis</h3>
            {testMutation.data.matched_rule ? (
              <div className="space-y-2 text-sm">
                <p><span className="text-on-surface-variant">Regel:</span> <span className="text-on-surface">{testMutation.data.matched_rule}</span></p>
                <p><span className="text-on-surface-variant">Signatur-ID:</span> <code className="text-xs text-primary font-mono">{testMutation.data.signature_id}</code></p>
              </div>
            ) : (
              <p className="text-sm text-on-surface-variant">Keine Regel hat gematcht.</p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
