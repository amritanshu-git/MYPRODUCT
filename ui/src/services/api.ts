import { getApiBaseUrl } from "../config/env";
import { ApiRouteSegment } from "../enums/apiRouteSegment";

/**
 * Read the API version prefix from Vite env (matches FastAPI API_PREFIX).
 */
function getApiPrefix(): string {
  const raw = import.meta.env.VITE_API_PREFIX ?? "/api/v1";
  return raw.startsWith("/") ? raw : `/${raw}`;
}

/**
 * Turn FastAPI error JSON into a short message for the UI.
 */
function messageFromErrorBody(status: number, text: string): string {
  const trimmed = text.trim();
  if (!trimmed) {
    return `Request failed (${status})`;
  }
  try {
    const body = JSON.parse(trimmed) as { detail?: unknown };
    const d = body.detail;
    if (typeof d === "string") {
      return d;
    }
    if (d && typeof d === "object" && !Array.isArray(d)) {
      const inner = (d as { detail?: string; message_key?: string }).detail;
      if (typeof inner === "string") {
        return inner;
      }
    }
    if (Array.isArray(d) && d.length > 0) {
      const first = d[0] as { msg?: string };
      if (typeof first?.msg === "string") {
        return first.msg;
      }
    }
  } catch {
    // not JSON
  }
  return trimmed.length > 200 ? `${trimmed.slice(0, 200)}…` : trimmed;
}

/**
 * Build an absolute REST URL for a route segment under the versioned prefix.
 */
export function buildApiUrl(segment: ApiRouteSegment | string): string {
  const base = getApiBaseUrl();
  const prefix = getApiPrefix();
  const seg = String(segment).replace(/^\//, "");
  return `${base}${prefix}/${seg}`;
}

/**
 * Fetch public health JSON from the API.
 */
export async function fetchHealth(): Promise<unknown> {
  const url = buildApiUrl(ApiRouteSegment.HEALTH);
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`Health request failed: ${response.status}`);
  }
  return response.json();
}

/**
 * Request a short-lived JWT from the development token endpoint.
 */
export async function loginWithPassword(
  email: string,
  password: string,
): Promise<{
  access_token: string;
  expires_in_seconds: number;
  role: string;
}> {
  const url = buildApiUrl(ApiRouteSegment.AUTH_LOGIN);
  let response: Response;
  try {
    response = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
  } catch (err) {
    const isNetwork =
      err instanceof TypeError &&
      /failed to fetch|networkerror|load failed/i.test(String(err.message));
    if (isNetwork) {
      throw new Error(
        "Cannot reach the API. Start the API on port 5000 and set ui/.env VITE_API_BASE_URL (e.g. http://127.0.0.1:5000).",
      );
    }
    throw err;
  }
  if (!response.ok) {
    const text = await response.text();
    const msg = messageFromErrorBody(response.status, text);
    throw new Error(
      response.status === 503
        ? `Login unavailable: ${msg} (set MONGO_DATABASE and run insert-users.bat)`
        : `Login failed (${response.status}): ${msg}`,
    );
  }
  return response.json() as Promise<{
    access_token: string;
    expires_in_seconds: number;
    role: string;
  }>;
}

/**
 * Request a short-lived JWT from the development token endpoint.
 */
export async function requestDevAccessToken(subject: string): Promise<{
  access_token: string;
  expires_in_seconds: number;
}> {
  const url = buildApiUrl(ApiRouteSegment.AUTH_TOKEN);
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ subject }),
  });
  if (!response.ok) {
    const text = await response.text();
    throw new Error(`Token request failed: ${response.status} ${text}`);
  }
  return response.json() as Promise<{
    access_token: string;
    expires_in_seconds: number;
  }>;
}

/**
 * Call the JWT-protected documentation endpoint with a Bearer token.
 */
export async function fetchSecureDocumentation(
  accessToken: string,
): Promise<unknown> {
  const url = buildApiUrl(ApiRouteSegment.SECURE_DOCUMENTATION);
  const response = await fetch(url, {
    headers: { Authorization: `Bearer ${accessToken}` },
  });
  if (!response.ok) {
    const text = await response.text();
    throw new Error(`Secure doc failed: ${response.status} ${text}`);
  }
  return response.json();
}
