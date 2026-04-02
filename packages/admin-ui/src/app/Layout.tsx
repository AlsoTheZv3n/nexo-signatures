import { NavLink, Outlet } from "react-router-dom";
import { useAuthStore } from "@/stores/auth";

const navItems = [
  { to: "/dashboard", label: "Dashboard", icon: "dashboard" },
  { to: "/signatures", label: "Signaturen", icon: "draw" },
  { to: "/rules", label: "Regeln", icon: "filter_alt" },
  { to: "/attributes", label: "Attribute", icon: "group" },
  { to: "/tenants", label: "Tenants", icon: "domain" },
  { to: "/licenses", label: "Lizenzen", icon: "license" },
];

export function Layout() {
  const user = useAuthStore((s) => s.user);
  const logout = useAuthStore((s) => s.logout);

  return (
    <div className="flex h-screen bg-surface">
      {/* Sidebar — tonal layer, no border lines */}
      <aside className="h-screen w-64 fixed left-0 top-0 bg-surface-container flex flex-col z-50">
        <div className="p-6 mb-4">
          {/* Logo */}
          <div className="flex items-center gap-3 mb-8">
            <div className="w-8 h-8 bg-primary rounded-sm flex items-center justify-center">
              <span className="material-symbols-outlined text-surface font-bold" style={{ fontSize: "18px" }}>mail</span>
            </div>
            <div>
              <h1 className="font-headline font-bold text-on-surface text-lg leading-none tracking-tight">NEXO</h1>
              <p className="font-label font-medium text-[10px] uppercase tracking-widest text-on-surface-variant mt-1">Signatures</p>
            </div>
          </div>

          {/* User chip */}
          <div className="flex items-center space-x-3 p-2 bg-surface-container-high/30 rounded-sm">
            <div className="w-8 h-8 rounded-sm bg-surface-container-high flex items-center justify-center">
              <span className="material-symbols-outlined text-on-surface-variant" style={{ fontSize: "16px" }}>person</span>
            </div>
            <div className="min-w-0">
              <p className="font-bold text-xs text-on-surface truncate">{user?.name || user?.email}</p>
              <p className="text-[9px] text-primary/70 uppercase tracking-tighter">Admin</p>
            </div>
          </div>
        </div>

        <nav className="flex-1 px-3 space-y-1">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `flex items-center gap-3 px-4 py-3 font-label font-medium text-xs uppercase tracking-widest transition-all ${
                  isActive
                    ? "bg-surface-container-high text-primary rounded-sm translate-x-1"
                    : "text-on-surface-variant hover:bg-surface-container-high/50 hover:text-on-surface"
                }`
              }
            >
              {({ isActive }) => (
                <>
                  <span
                    className={`material-symbols-outlined ${isActive ? "text-primary" : "text-on-surface-variant"}`}
                    style={isActive ? { fontVariationSettings: "'FILL' 1" } : undefined}
                  >
                    {item.icon}
                  </span>
                  {item.label}
                </>
              )}
            </NavLink>
          ))}
        </nav>

        <div className="p-3 space-y-1" style={{ borderTop: "1px solid rgba(51,65,85,0.3)" }}>
          <button
            onClick={logout}
            className="w-full flex items-center gap-3 text-on-surface-variant px-4 py-2 font-label font-medium text-xs uppercase tracking-widest hover:bg-surface-container-high/50 hover:text-on-surface transition-all"
          >
            <span className="material-symbols-outlined">logout</span>
            Abmelden
          </button>
        </div>
      </aside>

      {/* Main content */}
      <main className="ml-64 flex-1 bg-surface p-12 lg:p-16 max-w-7xl relative technical-grid overflow-auto">
        <Outlet />
      </main>
    </div>
  );
}
