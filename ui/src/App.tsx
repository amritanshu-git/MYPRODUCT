import { useCallback, useEffect, useMemo, useState } from "react";
import "./App.css";
import { getApiBaseUrl, getAppEnvironment } from "./config/env";
import { AppEnvironment } from "./enums/appEnvironment";
import { LogLevel } from "./enums/logLevel";
import {
  fetchHealth,
  fetchSecureDocumentation,
  loginWithPassword,
  requestDevAccessToken,
} from "./services/api";
import { logUiEvent } from "./services/logger";

type AsyncStatus = "idle" | "loading" | "ok" | "error";

/**
 * Top-level responsive dashboard for exercising health, JWT, and secure routes.
 */
export default function App(): JSX.Element {
  const envLabel = useMemo(() => getAppEnvironment(), []);
  const apiBaseUrl = useMemo(() => {
    try {
      return getApiBaseUrl();
    } catch {
      return "(set VITE_API_BASE_URL in ui/.env)";
    }
  }, []);
  const [healthStatus, setHealthStatus] = useState<AsyncStatus>("idle");
  const [healthBody, setHealthBody] = useState<string>("");
  const [tokenStatus, setTokenStatus] = useState<AsyncStatus>("idle");
  const [tokenJwt, setTokenJwt] = useState<string>("");
  const [tokenError, setTokenError] = useState<string>("");
  const [secureStatus, setSecureStatus] = useState<AsyncStatus>("idle");
  const [secureBody, setSecureBody] = useState<string>("");
  const [loginEmail, setLoginEmail] = useState("user@user.com");
  /** Default matches demo user; change to adminpwd when using admin@admin.com */
  const [loginPassword, setLoginPassword] = useState("userpwd");
  const [loginStatus, setLoginStatus] = useState<AsyncStatus>("idle");
  const [loginRole, setLoginRole] = useState<string>("");
  const [loginError, setLoginError] = useState<string>("");

  /**
   * Load health once on mount so the UI proves API connectivity immediately.
   */
  const loadHealth = useCallback(async () => {
    setHealthStatus("loading");
    setHealthBody("");
    await logUiEvent(LogLevel.INFO, "Health check requested", "App.loadHealth");
    try {
      const json = await fetchHealth();
      setHealthBody(JSON.stringify(json, null, 2));
      setHealthStatus("ok");
      await logUiEvent(LogLevel.INFO, "Health check succeeded", "App.loadHealth");
    } catch (err) {
      const message = err instanceof Error ? err.message : String(err);
      setHealthBody(message);
      setHealthStatus("error");
      await logUiEvent(LogLevel.ERROR, message, "App.loadHealth");
    }
  }, []);

  useEffect(() => {
    void loadHealth();
  }, [loadHealth]);

  /**
   * Obtain a JWT from the non-production token route for subsequent protected calls.
   */
  const loadToken = useCallback(async () => {
    setTokenStatus("loading");
    setTokenJwt("");
    setTokenError("");
    await logUiEvent(LogLevel.INFO, "Dev token requested", "App.loadToken");
    try {
      const json = await requestDevAccessToken("ui-smoke-user");
      setTokenJwt(json.access_token);
      setTokenStatus("ok");
      await logUiEvent(LogLevel.INFO, "Dev token issued", "App.loadToken");
    } catch (err) {
      const message = err instanceof Error ? err.message : String(err);
      setTokenError(message);
      setTokenStatus("error");
      await logUiEvent(LogLevel.ERROR, message, "App.loadToken");
    }
  }, []);

  /**
   * Call the JWT-protected documentation endpoint using the last issued token.
   */
  const submitLogin = useCallback(async () => {
    setLoginError("");
    setLoginRole("");
    const pwd = loginPassword.trim();
    if (!pwd) {
      setLoginStatus("error");
      setLoginError("Enter a password (demo: userpwd or adminpwd).");
      return;
    }
    setLoginStatus("loading");
    await logUiEvent(LogLevel.INFO, "Password login requested", "App.submitLogin");
    try {
      const json = await loginWithPassword(loginEmail.trim(), pwd);
      setTokenJwt(json.access_token);
      setLoginRole(json.role);
      setLoginStatus("ok");
      await logUiEvent(LogLevel.INFO, "Password login succeeded", "App.submitLogin");
    } catch (err) {
      const message = err instanceof Error ? err.message : String(err);
      setLoginError(message);
      setLoginStatus("error");
      await logUiEvent(LogLevel.ERROR, message, "App.submitLogin");
    }
  }, [loginEmail, loginPassword]);

  const loadSecureDoc = useCallback(async () => {
    if (!tokenJwt) {
      setSecureStatus("error");
      setSecureBody("Sign in with email/password or request a dev token first.");
      return;
    }
    setSecureStatus("loading");
    setSecureBody("");
    await logUiEvent(LogLevel.INFO, "Secure doc requested", "App.loadSecureDoc");
    try {
      const json = await fetchSecureDocumentation(tokenJwt);
      setSecureBody(JSON.stringify(json, null, 2));
      setSecureStatus("ok");
      await logUiEvent(LogLevel.INFO, "Secure doc succeeded", "App.loadSecureDoc");
    } catch (err) {
      const message = err instanceof Error ? err.message : String(err);
      setSecureBody(message);
      setSecureStatus("error");
      await logUiEvent(LogLevel.ERROR, message, "App.loadSecureDoc");
    }
  }, [tokenJwt]);

  const tokenButtonDisabled =
    envLabel === AppEnvironment.PRODUCTION || tokenStatus === "loading";

  return (
    <div className="app-shell">
      <header className="app-header">
        <h1 className="app-title">MYPRODUCT</h1>
        <span className="app-badge">
          <span aria-hidden="true">●</span>
          <span>UI env: {envLabel}</span>
        </span>
      </header>

      <section className="grid" aria-label="API checks">
        <article className="card span-6">
          <h2>Login (MongoDB users)</h2>
          <p className="muted">
            POST <code>/api/v1/auth/login</code> — demo accounts:{" "}
            <code>user@user.com</code> / <code>userpwd</code>,{" "}
            <code>admin@admin.com</code> / <code>adminpwd</code> (run{" "}
            <code>insert-users.bat</code> first). API base:{" "}
            <code>{apiBaseUrl}</code> — restart <code>npm run dev</code> after changing{" "}
            <code>ui/.env</code>.
          </p>
          <div className="form-stack">
            <label className="field">
              <span className="field-label">Email</span>
              <input
                className="input"
                type="email"
                autoComplete="username"
                value={loginEmail}
                onChange={(e) => setLoginEmail(e.target.value)}
              />
            </label>
            <label className="field">
              <span className="field-label">Password</span>
              <input
                className="input"
                type="password"
                autoComplete="current-password"
                value={loginPassword}
                onChange={(e) => setLoginPassword(e.target.value)}
              />
            </label>
          </div>
          <div className="actions">
            <button
              type="button"
              className="btn"
              onClick={() => void submitLogin()}
              disabled={loginStatus === "loading"}
            >
              {loginStatus === "loading" ? "Signing in…" : "Sign in"}
            </button>
          </div>
          <p className="muted" style={{ marginTop: "0.75rem" }}>
            Role:{" "}
            <code>{loginRole || "—"}</code>
            {loginError ? (
              <>
                {" "}
                <span className="error-text">{loginError}</span>
              </>
            ) : null}
          </p>
        </article>

        <article className="card span-6">
          <h2>Health (GET)</h2>
          <p className="muted">
            Public liveness probe: <code>/api/v1/health</code>
          </p>
          <div className="actions">
            <button
              type="button"
              className="btn"
              onClick={() => void loadHealth()}
              disabled={healthStatus === "loading"}
            >
              {healthStatus === "loading" ? "Loading…" : "Refresh health"}
            </button>
          </div>
          <pre className="pre" role="status">
            {healthBody || "—"}
          </pre>
        </article>

        <article className="card span-6">
          <h2>JWT workflow</h2>
          <p className="muted">
            POST <code>/api/v1/auth/token</code> (disabled in production), then GET{" "}
            <code>/api/v1/secure/documentation</code> with{" "}
            <code>Authorization: Bearer …</code>
          </p>
          <div className="actions">
            <button
              type="button"
              className="btn"
              onClick={() => void loadToken()}
              disabled={tokenButtonDisabled}
            >
              {tokenStatus === "loading" ? "Requesting token…" : "Get dev token"}
            </button>
            <button
              type="button"
              className="btn"
              onClick={() => void loadSecureDoc()}
              disabled={secureStatus === "loading" || !tokenJwt}
            >
              {secureStatus === "loading" ? "Calling…" : "Call secure doc (GET)"}
            </button>
          </div>
          <p className="muted" style={{ marginTop: "0.75rem" }}>
            Token (truncated):{" "}
            <code>
              {tokenJwt
                ? `${tokenJwt.slice(0, 36)}…`
                : tokenError || "—"}
            </code>
          </p>
          <pre className="pre" role="status">
            {secureBody || "—"}
          </pre>
        </article>
      </section>

      <footer className="footer">
        Responsive layout uses fluid spacing and a 12-column grid. Product details
        will be added later.
      </footer>
    </div>
  );
}
