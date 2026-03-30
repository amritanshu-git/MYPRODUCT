import { AppEnvironment } from "../enums/appEnvironment";

/**
 * Resolve the public API base URL from Vite env (no hardcoded hosts in components).
 */
export function getApiBaseUrl(): string {
  const raw = import.meta.env.VITE_API_BASE_URL;
  if (!raw || String(raw).trim() === "") {
    throw new Error("VITE_API_BASE_URL is not set in ui/.env");
  }
  return String(raw).replace(/\/$/, "");
}

/**
 * Map VITE_APP_ENV to the shared AppEnvironment enum.
 */
export function getAppEnvironment(): AppEnvironment {
  const raw = (import.meta.env.VITE_APP_ENV ?? "development").toLowerCase();
  if (raw === AppEnvironment.PRODUCTION) return AppEnvironment.PRODUCTION;
  if (raw === AppEnvironment.STAGING) return AppEnvironment.STAGING;
  if (raw === AppEnvironment.TEST) return AppEnvironment.TEST;
  return AppEnvironment.DEVELOPMENT;
}
