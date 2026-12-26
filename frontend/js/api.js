/**
 * REST API Client for TalentLens AI FastAPI backend.
 * Resolution order:
 *   1. window.TALENTLENS_API_BASE (explicit override)
 *   2. window.PROJECT_CONFIG.apiBaseUrl (recommended for Firebase Hosting -> Render)
 *   3. Same-origin ("") when served directly by FastAPI (port 8000 or Render)
 *   4. Local dev fallback ("http://127.0.0.1:8000")
 */
(function () {
  const host = window.location.hostname;
  const isFirebaseHost = host.endsWith(".web.app") || host.endsWith(".firebaseapp.com");
  const configuredBase = (
    window.TALENTLENS_API_BASE ||
    (window.PROJECT_CONFIG && window.PROJECT_CONFIG.apiBaseUrl) ||
    ""
  ).trim().replace(/\/+$/, "");

  const sameOriginBackend =
    window.location.protocol.startsWith("http") &&
    !isFirebaseHost &&
    (window.location.port === "8000" || (host !== "localhost" && host !== "127.0.0.1"));

  const API_BASE = configuredBase || (sameOriginBackend ? "" : (isFirebaseHost ? "" : "http://127.0.0.1:8000"));
  const MISSING_REMOTE_API = isFirebaseHost && !configuredBase;

  async function request(path, options = {}) {
    if (MISSING_REMOTE_API) {
      throw new Error(
        "Frontend is live on Firebase Hosting, but apiBaseUrl is not set yet. Deploy the backend on Render, then set apiBaseUrl in frontend/js/project-config.js and redeploy."
      );
    }

    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), options.timeoutMs || 30000);
    try {
      const response = await fetch(`${API_BASE}${path}`, {
        ...options,
        signal: controller.signal
      });
      const contentType = response.headers.get("content-type") || "";
      const data = contentType.includes("application/json") ? await response.json() : await response.text();
      if (!response.ok) {
        const message = typeof data === "object" && data !== null
          ? (data.detail || JSON.stringify(data))
          : (data || `HTTP ${response.status}`);
        throw new Error(typeof message === "string" ? message : "Validation failed. Please check your inputs.");
      }
      return data;
    } catch (err) {
      if (err.name === "AbortError") {
        throw new Error("Request timed out. If using Render free tier, wait ~30 seconds for cold start and retry.");
      }
      if (err.message === "Failed to fetch") {
        throw new Error("Cannot connect to the Python AI backend. Verify the backend URL is running and CORS allows this site.");
      }
      throw err;
    } finally {
      clearTimeout(timeoutId);
    }
  }

  window.API = {
    baseUrl: API_BASE,
    isFirebaseHost,
    missingRemoteApi: MISSING_REMOTE_API,
    getHealth: () => request("/api/v1/health"),
    getRoles: () => request("/api/v1/roles"),
    getSamples: () => request("/api/v1/samples"),
    getModelInfo: () => request("/api/v1/model-info"),
    getStats: () => request("/api/v1/stats"),
    getHistory: (limit = 30) => request(`/api/v1/history?limit=${limit}`),
    getHistoryDetail: (id) => request(`/api/v1/history/${id}`),
    deleteHistory: (id) => request(`/api/v1/history/${id}`, { method: "DELETE" }),
    analyzeText: (payload) =>
      request("/api/v1/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      }),
    analyzeFile: (formData) =>
      request("/api/v1/analyze-file", {
        method: "POST",
        body: formData
      })
  };
})();
