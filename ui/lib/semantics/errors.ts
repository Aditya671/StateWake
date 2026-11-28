/** Translate known read/write failures without exposing raw transport details. */
export function presentError(error: unknown): { title: string; description: string } {
  const e = typeof error === "object" && error !== null ? error as { category?: string; code?: string; retryable?: boolean } : {};
  const code = typeof e.code === "string" ? e.code : "";
  const result = (title: string, description: string) => ({ title, description: description + (/^[A-Z][A-Z0-9_]{0,79}$/.test(code) ? ` (Reference: ${code})` : "") });
  if (code === "NOT_CONFIGURED" || code.endsWith("_NOT_CONFIGURED")) return result("Setup required", "Ask your administrator to connect the evidence source.");
  if (code === "REPORT_BASIS_MISMATCH") return result("Review does not match this report", "Do not submit changes. Reload the report and confirm its identity.");
  if (code.endsWith("_TOO_LARGE")) return result("Data exceeds the read limit", "Ask your administrator to check the configured limit.");
  if (/^INVALID_.*_SOURCE$/.test(code) || ["INVALID_HISTORY", "INVALID_REPORT", "INVALID_RUNTIME_CONTAINMENT_SNAPSHOT"].includes(code)) return result("Records could not be verified", "Do not rely on this result. Ask your administrator to investigate.");
  switch (e.category) {
    case "unauthenticated": return result("Authentication required", "Contact your administrator if you cannot sign in.");
    case "forbidden": return result("Access denied", "You do not have permission for this action.");
    case "not-found": return result("Record not found", "Check the record ID or source configuration.");
    case "conflict": return result("Record conflict", "Refresh and check the exact report before trying again.");
    case "invalid-request": return result("Request could not be accepted", "Check the supplied information and evidence requirements.");
    case "rate-limited": return result("Too many requests", "Try again later.");
    case "network": case "timeout": return result("Could not reach StateWake", "Check the connection and try again.");
    case "unavailable": return result("Service unavailable", "The result is not available. Contact your administrator or try again later.");
    default: return result("Unable to complete request", "No successful result can be inferred. Contact your administrator if the problem persists.");
  }
}
