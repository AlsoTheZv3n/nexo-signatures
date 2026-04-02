import axios, { AxiosInstance, AxiosError } from "axios";
import { getAccessToken } from "../auth/msal";

const NEXO_API_URL = process.env.NEXO_API_URL || "https://api.nexo.ch";

interface SignatureResponse {
  html: string;
  signature_id: string;
}

const MAX_RETRIES = 2;
const RETRY_DELAY_MS = 500;

function createClient(): AxiosInstance {
  const client = axios.create({
    baseURL: NEXO_API_URL,
    timeout: 10_000,
    headers: {
      "Content-Type": "application/json",
    },
  });

  // Request interceptor: attach Bearer token
  client.interceptors.request.use(async (config) => {
    const token = await getAccessToken();
    config.headers.Authorization = `Bearer ${token}`;
    return config;
  });

  return client;
}

const client = createClient();

/**
 * Fetch the user's signature from the NEXO backend.
 */
export async function fetchSignature(
  recipientType: "internal" | "external" = "external",
  mode: "new" | "reply" | "forward" = "new"
): Promise<SignatureResponse | null> {
  for (let attempt = 0; attempt <= MAX_RETRIES; attempt++) {
    try {
      const response = await client.get<SignatureResponse>("/api/v1/addin/signature", {
        params: {
          recipient_type: recipientType,
          mode: mode,
        },
      });
      return response.data;
    } catch (error) {
      const axiosError = error as AxiosError;

      // Don't retry on 4xx (client errors)
      if (axiosError.response && axiosError.response.status >= 400 && axiosError.response.status < 500) {
        if (axiosError.response.status === 404) {
          return null; // No signature configured
        }
        throw error;
      }

      // Retry on 5xx or network errors
      if (attempt < MAX_RETRIES) {
        await new Promise((resolve) => setTimeout(resolve, RETRY_DELAY_MS * (attempt + 1)));
        continue;
      }

      throw error;
    }
  }

  return null;
}

/**
 * Fetch all available signatures for the taskpane picker.
 */
export async function fetchAllSignatures(): Promise<SignatureResponse[]> {
  try {
    const response = await client.get<SignatureResponse[]>("/api/v1/addin/signatures");
    return response.data;
  } catch {
    return [];
  }
}
