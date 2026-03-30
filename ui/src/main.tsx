import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "./index.css";
import App from "./App.tsx";
import { logUiEvent } from "./services/logger";
import { LogLevel } from "./enums/logLevel";

/**
 * Bootstrap the React tree and record a startup line in the server-side UI log.
 */
async function bootstrap(): Promise<void> {
  await logUiEvent(LogLevel.INFO, "React shell mounted", "main.bootstrap");
  createRoot(document.getElementById("root")!).render(
    <StrictMode>
      <App />
    </StrictMode>,
  );
}

void bootstrap();
