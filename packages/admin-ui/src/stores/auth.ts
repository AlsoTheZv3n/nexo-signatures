import { create } from "zustand";
import { persist } from "zustand/middleware";

interface User {
  id: string;
  email: string;
  name: string;
  role: string;
}

interface AuthState {
  token: string | null;
  user: User | null;
  tenantId: string | null;
  isAuthenticated: boolean;
  login: (token: string, user: User, tenantId: string) => void;
  logout: () => void;
  setTenant: (tenantId: string) => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      token: null,
      user: null,
      tenantId: null,
      isAuthenticated: false,
      login: (token, user, tenantId) =>
        set({ token, user, tenantId, isAuthenticated: true }),
      logout: () =>
        set({ token: null, user: null, tenantId: null, isAuthenticated: false }),
      setTenant: (tenantId) => set({ tenantId }),
    }),
    { name: "nexo-auth" }
  )
);
