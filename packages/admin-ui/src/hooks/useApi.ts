import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";

// --- Tenants ---
export function useTenants() {
  return useQuery({
    queryKey: ["tenants"],
    queryFn: () => api.get("/tenants").then((r) => r.data),
  });
}

export function useTenant(id: string) {
  return useQuery({
    queryKey: ["tenants", id],
    queryFn: () => api.get(`/tenants/${id}`).then((r) => r.data),
    enabled: !!id,
  });
}

export function useCreateTenant() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: Record<string, unknown>) => api.post("/tenants", data).then((r) => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["tenants"] }),
  });
}

export function useUpdateTenant(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: Record<string, unknown>) => api.put(`/tenants/${id}`, data).then((r) => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["tenants"] }),
  });
}

export function useDeleteTenant(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api.delete(`/tenants/${id}`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["tenants"] }),
  });
}

// --- Signatures ---
export function useSignatures() {
  return useQuery({
    queryKey: ["signatures"],
    queryFn: () => api.get("/signatures").then((r) => r.data),
  });
}

export function useSignature(id: string) {
  return useQuery({
    queryKey: ["signatures", id],
    queryFn: () => api.get(`/signatures/${id}`).then((r) => r.data),
    enabled: !!id,
  });
}

export function useCreateSignature() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: Record<string, unknown>) => api.post("/signatures", data).then((r) => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["signatures"] }),
  });
}

export function useUpdateSignature(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: Record<string, unknown>) => api.put(`/signatures/${id}`, data).then((r) => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["signatures"] }),
  });
}

export function useDeleteSignature(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api.delete(`/signatures/${id}`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["signatures"] }),
  });
}

// --- Rules ---
export function useRules() {
  return useQuery({
    queryKey: ["rules"],
    queryFn: () => api.get("/rules").then((r) => r.data),
  });
}

export function useCreateRule() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: Record<string, unknown>) => api.post("/rules", data).then((r) => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["rules"] }),
  });
}

export function useUpdateRule(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: Record<string, unknown>) => api.put(`/rules/${id}`, data).then((r) => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["rules"] }),
  });
}

export function useDeleteRule(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api.delete(`/rules/${id}`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["rules"] }),
  });
}

export function useTestRule() {
  return useMutation({
    mutationFn: (data: { sender_email: string; recipients: string[]; message_type: string }) =>
      api.post("/rules/test", data).then((r) => r.data),
  });
}

// --- Licenses ---
export function useLicenses() {
  return useQuery({
    queryKey: ["licenses"],
    queryFn: () => api.get("/licenses").then((r) => r.data),
  });
}

export function useLicenseUsage() {
  return useQuery({
    queryKey: ["licenses", "usage"],
    queryFn: () => api.get("/licenses/usage").then((r) => r.data),
  });
}
