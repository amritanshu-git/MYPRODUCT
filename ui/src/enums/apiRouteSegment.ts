/**
 * Path segments under the configured API prefix (keeps fetch URLs consistent).
 */
export enum ApiRouteSegment {
  HEALTH = "health",
  SECURE_DOCUMENTATION = "secure/documentation",
  AUTH_TOKEN = "auth/token",
  AUTH_LOGIN = "auth/login",
  LOGS_UI = "logs/ui",
}
