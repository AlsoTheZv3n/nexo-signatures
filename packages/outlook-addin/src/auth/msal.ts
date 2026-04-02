import { PublicClientApplication, Configuration, AuthenticationResult, SilentRequest } from "@azure/msal-browser";

const NEXO_API_URL = process.env.NEXO_API_URL || "https://api.nexo.ch";
const AZURE_CLIENT_ID = process.env.AZURE_CLIENT_ID || "YOUR_AZURE_CLIENT_ID";

const msalConfig: Configuration = {
  auth: {
    clientId: AZURE_CLIENT_ID,
    authority: "https://login.microsoftonline.com/common",
    redirectUri: `${NEXO_API_URL}/auth/callback`,
  },
  cache: {
    cacheLocation: "sessionStorage",
    storeAuthStateInCookie: false,
  },
};

const msalInstance = new PublicClientApplication(msalConfig);

const loginScopes = ["user.read", "profile", "openid"];

let cachedToken: string | null = null;
let tokenExpiry: number = 0;

/**
 * Get an access token using Office SSO first, falling back to MSAL interactive.
 */
export async function getAccessToken(): Promise<string> {
  // Return cached token if still valid (with 5 min buffer)
  if (cachedToken && Date.now() < tokenExpiry - 300_000) {
    return cachedToken;
  }

  // Try Office SSO first
  try {
    const ssoToken = await Office.auth.getAccessToken({
      allowSignInPrompt: false,
      allowConsentPrompt: false,
    });
    cachedToken = ssoToken;
    // SSO tokens are typically valid for ~1 hour
    tokenExpiry = Date.now() + 3_600_000;
    return ssoToken;
  } catch {
    // SSO not available or failed – fall back to MSAL
  }

  // Try MSAL silent acquisition
  try {
    await msalInstance.initialize();
    const accounts = msalInstance.getAllAccounts();
    if (accounts.length > 0) {
      const silentRequest: SilentRequest = {
        scopes: loginScopes,
        account: accounts[0],
      };
      const result: AuthenticationResult = await msalInstance.acquireTokenSilent(silentRequest);
      cachedToken = result.accessToken;
      tokenExpiry = result.expiresOn?.getTime() ?? Date.now() + 3_600_000;
      return result.accessToken;
    }
  } catch {
    // Silent failed – need interactive
  }

  // MSAL interactive login (popup)
  try {
    const result = await msalInstance.acquireTokenPopup({
      scopes: loginScopes,
    });
    cachedToken = result.accessToken;
    tokenExpiry = result.expiresOn?.getTime() ?? Date.now() + 3_600_000;
    return result.accessToken;
  } catch (error) {
    throw new Error(`Failed to acquire token: ${error}`);
  }
}

/**
 * Clear cached token (for logout or token refresh).
 */
export function clearToken(): void {
  cachedToken = null;
  tokenExpiry = 0;
}
