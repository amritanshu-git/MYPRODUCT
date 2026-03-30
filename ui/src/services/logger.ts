import { buildApiUrl } from "./api";
import { ApiRouteSegment } from "../enums/apiRouteSegment";
import { LogLevel } from "../enums/logLevel";

/**
 * Append a structured line to logs/ui.txt on the server via the ingest API.
 * Failures are swallowed so logging never breaks the UI.
 */
export async function logUiEvent(
  level: LogLevel,
  message: string,
  context?: string,
): Promise<void> {
  try {
    const url = buildApiUrl(ApiRouteSegment.LOGS_UI);
    await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        level,
        message,
        context,
      }),
    });
  } catch {
    // Intentionally quiet: logging must not surface as user-facing errors.
  }
}
