import { Link } from "react-router-dom";
import { useRules, useDeleteRule } from "@/hooks/useApi";
import { useState } from "react";

export function RuleListPage() {
  const { data: rules, isLoading } = useRules();
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const deleteMutation = useDeleteRule(deletingId ?? "");

  function handleDelete(id: string, name: string) {
    if (!confirm(`Regel "${name}" wirklich löschen?`)) return;
    setDeletingId(id);
    deleteMutation.mutate();
  }

  return (
    <div>
      <header className="mb-12 border-l-2 border-primary pl-8">
        <div className="flex items-center gap-2 text-primary font-label text-xs font-bold uppercase tracking-[0.2em] mb-4">
          <span className="w-2 h-2 bg-primary rounded-full animate-pulse" />Rule Engine
        </div>
        <h2 className="text-5xl font-bold tracking-tighter text-on-surface font-headline mb-4">Regeln</h2>
        <div className="flex gap-4 mt-6">
          <Link to="/rules/new" className="px-6 py-3 bg-primary text-surface rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-primary-dim transition-colors">Neue Regel</Link>
          <Link to="/rules/tester" className="px-6 py-3 text-primary rounded-sm font-label text-xs font-bold uppercase tracking-widest hover:bg-surface-container-high/50 transition-colors" style={{ border: "1px solid rgba(96,165,250,0.3)" }}>Rule Tester</Link>
        </div>
      </header>

      {isLoading ? (
        <p className="text-on-surface-variant">Laden...</p>
      ) : !rules?.length ? (
        <div className="text-center py-20 bg-surface-container/50" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
          <p className="text-on-surface-variant">Keine Regeln. <Link to="/rules/new" className="text-primary hover:underline">Erstellen</Link></p>
        </div>
      ) : (
        <div className="bg-surface-container/50 backdrop-blur-sm overflow-hidden" style={{ border: "1px solid rgba(51,65,85,0.3)" }}>
          <table className="w-full">
            <thead>
              <tr className="bg-surface-container-high/30">
                <th className="text-left px-6 py-4 text-[10px] font-label font-bold text-on-surface-variant uppercase tracking-[0.2em]">Priorität</th>
                <th className="text-left px-6 py-4 text-[10px] font-label font-bold text-on-surface-variant uppercase tracking-[0.2em]">Name</th>
                <th className="text-left px-6 py-4 text-[10px] font-label font-bold text-on-surface-variant uppercase tracking-[0.2em]">Sender</th>
                <th className="text-left px-6 py-4 text-[10px] font-label font-bold text-on-surface-variant uppercase tracking-[0.2em]">Empfänger</th>
                <th className="text-left px-6 py-4 text-[10px] font-label font-bold text-on-surface-variant uppercase tracking-[0.2em]">Modus</th>
                <th className="text-left px-6 py-4 text-[10px] font-label font-bold text-on-surface-variant uppercase tracking-[0.2em]">Status</th>
                <th className="text-right px-6 py-4"></th>
              </tr>
            </thead>
            <tbody>
              {rules.map((rule: { id: string; name: string; priority: number; sender_scope: string; recipient_scope: string; mode: string; is_active: boolean }) => (
                <tr key={rule.id} className="hover:bg-surface-container-high/20 transition-colors">
                  <td className="px-6 py-4 text-sm font-mono text-on-surface-variant">{rule.priority}</td>
                  <td className="px-6 py-4 text-sm font-medium text-on-surface">{rule.name}</td>
                  <td className="px-6 py-4 text-sm text-on-surface-variant capitalize">{rule.sender_scope}</td>
                  <td className="px-6 py-4 text-sm text-on-surface-variant capitalize">{rule.recipient_scope}</td>
                  <td className="px-6 py-4 text-sm text-on-surface-variant capitalize">{rule.mode}</td>
                  <td className="px-6 py-4">
                    <span className={`inline-flex items-center gap-1.5 text-[10px] font-label uppercase tracking-widest ${rule.is_active ? "text-emerald-400" : "text-on-surface-variant/50"}`}>
                      <span className={`w-1.5 h-1.5 rounded-full ${rule.is_active ? "bg-emerald-400" : "bg-on-surface-variant/30"}`} />
                      {rule.is_active ? "Aktiv" : "Inaktiv"}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-right space-x-4">
                    <Link to={`/rules/${rule.id}/edit`} className="text-xs text-primary hover:underline font-label uppercase tracking-widest">Edit</Link>
                    <button onClick={() => handleDelete(rule.id, rule.name)} className="text-xs text-red-400 hover:underline font-label uppercase tracking-widest">Del</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
