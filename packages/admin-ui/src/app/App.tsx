import { Routes, Route, Navigate } from "react-router-dom";
import { useAuthStore } from "@/stores/auth";
import { Layout } from "./Layout";
import { LoginPage } from "@/pages/Login";
import { DashboardPage } from "@/pages/Dashboard/DashboardPage";
import { SignatureListPage } from "@/pages/Signatures/SignatureListPage";
import { SignatureEditorPage } from "@/pages/Signatures/SignatureEditorPage";
import { RuleListPage } from "@/pages/Rules/RuleListPage";
import { RuleEditorPage } from "@/pages/Rules/RuleEditorPage";
import { RuleTesterPage } from "@/pages/Rules/RuleTesterPage";
import { AttributeManagerPage } from "@/pages/Attributes/AttributeManagerPage";
import { CustomAttributesPage } from "@/pages/Attributes/CustomAttributesPage";
import { CsvImportPage } from "@/pages/Attributes/CsvImportPage";
import { TenantListPage } from "@/pages/Tenants/TenantListPage";
import { OnboardingWizardPage } from "@/pages/Tenants/OnboardingWizardPage";
import { LicenseManagerPage } from "@/pages/Licenses/LicenseManagerPage";

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  if (!isAuthenticated) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

export function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route
        path="/"
        element={
          <ProtectedRoute>
            <Layout />
          </ProtectedRoute>
        }
      >
        <Route index element={<Navigate to="/dashboard" replace />} />
        <Route path="dashboard" element={<DashboardPage />} />
        <Route path="signatures" element={<SignatureListPage />} />
        <Route path="signatures/new" element={<SignatureEditorPage />} />
        <Route path="signatures/:id/edit" element={<SignatureEditorPage />} />
        <Route path="rules" element={<RuleListPage />} />
        <Route path="rules/new" element={<RuleEditorPage />} />
        <Route path="rules/:id/edit" element={<RuleEditorPage />} />
        <Route path="rules/tester" element={<RuleTesterPage />} />
        <Route path="attributes" element={<AttributeManagerPage />} />
        <Route path="attributes/custom" element={<CustomAttributesPage />} />
        <Route path="attributes/import" element={<CsvImportPage />} />
        <Route path="tenants" element={<TenantListPage />} />
        <Route path="tenants/new" element={<OnboardingWizardPage />} />
        <Route path="licenses" element={<LicenseManagerPage />} />
      </Route>
    </Routes>
  );
}
