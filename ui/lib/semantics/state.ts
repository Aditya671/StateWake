export type StateTone = "success" | "error" | "warning" | "processing" | "default";

const KNOWN_STATES: Readonly<Record<string, { label: string; tone: StateTone }>> = {
  accept: { label: "Accept", tone: "success" },
  accepted: { label: "Accepted", tone: "success" },
  accepted_with_limitations: { label: "Accepted with limitations", tone: "warning" },
  review: { label: "Needs review", tone: "warning" },
  requires_reverification: { label: "Verify again", tone: "warning" },
  reject: { label: "Reject", tone: "error" },
  rejected: { label: "Rejected", tone: "error" },
  undecided: { label: "Undecided", tone: "default" },
  "not-approval": { label: "Not an approval", tone: "default" },
  "requires-human-approval": { label: "Approval required", tone: "warning" },
  approved: { label: "Approved", tone: "success" },
  pending: { label: "Pending", tone: "warning" },
  "not-requested": { label: "Not requested", tone: "default" },
  verified: { label: "Verified", tone: "success" },
  unverified: { label: "Not verified", tone: "error" },
  "not-checked": { label: "Not checked", tone: "default" },
  reliable: { label: "Reliable", tone: "success" },
  degraded: { label: "Degraded", tone: "warning" },
  unreliable: { label: "Unreliable", tone: "error" },
  recovered: { label: "Recovered", tone: "processing" },
  reverified: { label: "Verified again", tone: "success" },
  resolved: { label: "Resolved", tone: "success" },
  active: { label: "Active", tone: "success" },
  revoked: { label: "Revoked", tone: "error" },
  superseded: { label: "Replaced", tone: "warning" },
  unresolved: { label: "Unresolved", tone: "warning" },
  untrusted: { label: "Not trusted", tone: "warning" },
  ALLOW: { label: "Allowed by policy", tone: "success" },
  ALLOW_WITH_LIMITATIONS: { label: "Allowed with limitations", tone: "warning" },
  DENY: { label: "Denied by policy", tone: "error" },
  "publication-recorded": { label: "Publication recorded", tone: "success" },
  "publication-not-recorded": { label: "No publication record", tone: "default" },
  unknown: { label: "Unknown", tone: "default" },
  detected: { label: "Detected", tone: "warning" },
  preserved: { label: "Evidence preserved", tone: "processing" },
  contained: { label: "Contained", tone: "processing" },
  assessed: { label: "Assessed", tone: "processing" },
  unsigned: { label: "Signature not recorded", tone: "default" },
  "trust-state-unauthenticated": { label: "Trust state not authenticated", tone: "warning" },
  "trust-state-unconfigured": { label: "Trust source not configured", tone: "default" },
  available: { label: "Available", tone: "default" },
  partially_available: { label: "Some files available", tone: "warning" },
  yanked: { label: "Yanked from normal installs", tone: "warning" },
  unavailable: { label: "Unavailable", tone: "default" },
  expired: { label: "Expired", tone: "warning" },
  failed: { label: "Failed", tone: "error" },
  planned: { label: "Planned", tone: "default" },
  applied: { label: "Applied", tone: "processing" },
  request_admitted: { label: "Request admitted", tone: "success" },
  authentication_failed: { label: "Authentication failed", tone: "error" },
  authorization_denied: { label: "Access denied", tone: "error" },
  request_rejected: { label: "Request rejected", tone: "warning" },
  medium: { label: "Medium", tone: "warning" },
  high: { label: "High", tone: "error" },
  low: { label: "Low", tone: "default" },
  none: { label: "None", tone: "default" },
  open: { label: "Open", tone: "warning" },
  "not-recorded": { label: "Not recorded", tone: "default" },
  "not-required-by-format": { label: "Not required by this proof format", tone: "default" },
  "requirements-met": { label: "Requirements met", tone: "success" },
  "requirements-not-met": { label: "Requirements not met", tone: "warning" },
  "not-verified": { label: "Not verified", tone: "error" },
};

export function stateFacetPresentation(value: string): { label: string; tone: StateTone } {
  return (Object.prototype.hasOwnProperty.call(KNOWN_STATES, value) ? KNOWN_STATES[value] : undefined) ?? {
    label: `Status unavailable (${value})`,
    tone: "default",
  };
}

/** Preparation is distinct from successful proof verification and authorization. */
export function assuranceLabel(value: string | null | undefined): string {
  switch (value) {
    case "structural": return "Structure checked only";
    case "workspace_contracts": return "Stored evidence checked";
    case "verified_sources": return "Proof sources verified";
    default: return "Assurance not recorded or recognized";
  }
}

/** Missing responses do not establish empty collections. */
export function retrievedCount(items: readonly unknown[] | null | undefined): number | string {
  return items == null ? "—" : items.length;
}

/** Known technical identifiers; retain unknown/custom values verbatim. */
const TECHNICAL_LABELS: Readonly<Record<string, string>> = {
  final_output_only: "Final output only",
  conventional_logs: "Conventional logs",
  structured_traces: "Structured traces",
  statewake_full: "StateWake",
  change_requested: "Change requested",
  review_complete: "Review complete",
  observation: "Observation",
  question: "Question",
  finding: "Finding",
  "native_capture.capacity": "Capture capacity reached",
  "native_capture.persist": "Saving captured evidence",
  "native_capture.invalid_stage": "Invalid capture stage",
  "langchain.unpaired_callback": "LangChain callback without matching start",
  "langchain.callback": "LangChain callback",
  "langchain.llm_start": "LangChain model start",
  "langchain.chat_model_start": "LangChain chat model start",
  "langchain.model_contract": "LangChain model evidence",
  "langchain.model_identity": "LangChain model identity",
  "langchain.tool_start": "LangChain tool start",
  "langchain.tool_contract": "LangChain tool evidence",
  "langchain.tool_identity": "LangChain tool identity",
  "langchain.retriever_start": "LangChain retrieval start",
  "langchain.retrieval_contract": "LangChain retrieval evidence",
  "langgraph.snapshot": "LangGraph state snapshot",
  "llamaindex.timestamp_invalid": "LlamaIndex invalid timestamp",
  "llamaindex.retrieval_contract": "LlamaIndex retrieval evidence",
  "llamaindex.event": "LlamaIndex event",
  "agents.trace_end": "OpenAI Agents trace completion",
  "agents.generation_contract": "OpenAI Agents generation evidence",
  "agents.response_contract": "OpenAI Agents response evidence",
  "agents.tool_contract": "OpenAI Agents tool evidence",
  "agents.span_end": "OpenAI Agents span completion",
  "opentelemetry.span_end": "OpenTelemetry span completion",
};

export function technicalLabel(value: string): string {
  return (Object.prototype.hasOwnProperty.call(TECHNICAL_LABELS, value) ? TECHNICAL_LABELS[value] : undefined) ?? value;
}
