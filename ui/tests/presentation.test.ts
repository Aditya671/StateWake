import { describe, expect, it } from "vitest";
import { assuranceLabel, retrievedCount, stateFacetPresentation, technicalLabel } from "../lib/semantics/state";
import { presentError } from "../lib/semantics/errors";

describe("user-facing assurance boundaries", () => {
  it("recognizes the overview's unverified alias without granting assurance", () => {
    expect(stateFacetPresentation("unverified")).toEqual(stateFacetPresentation("not-verified"));
    expect(stateFacetPresentation("unverified").tone).toBe("error");
  });
  it("keeps unknown and prototype-like values neutral", () => {
    for (const value of ["constructor", "__proto__", "toString", "future-state"]) expect(stateFacetPresentation(value).tone).toBe("default");
  });
  it("separates preparation from authorization", () => {
    expect(assuranceLabel("structural")).toBe("Structure checked only");
    expect(assuranceLabel("workspace_contracts")).toBe("Stored evidence checked");
    expect(assuranceLabel("verified_sources")).toBe("Proof sources verified");
    expect(assuranceLabel(undefined)).toContain("not recorded");
  });
  it("does not infer an empty review thread from a missing response", () => {
    expect(retrievedCount(null)).toBe("—");
    expect(retrievedCount(undefined)).toBe("—");
    expect(retrievedCount([])).toBe(0);
    expect(retrievedCount([{}, {}])).toBe(2);
  });
  it("separates publication records from signature and approval states", () => {
    expect(stateFacetPresentation("publication-not-recorded")).toEqual({ label: "No publication record", tone: "default" });
    expect(stateFacetPresentation("publication-recorded").label).toBe("Publication recorded");
    expect(stateFacetPresentation("not-checked").tone).toBe("default");
    expect(stateFacetPresentation("recovered").tone).toBe("processing");
  });
});

describe("user-facing errors", () => {
  it.each([
    [{ category: "not-found", code: "NOT_CONFIGURED" }, "Setup required"],
    [{ category: "invalid-request", code: "INVALID_REPORT" }, "Records could not be verified"],
    [{ category: "forbidden", code: "FORBIDDEN" }, "Access denied"],
    [{ category: "timeout", code: "TIMEOUT" }, "Could not reach StateWake"],
    [{ category: "not-found", code: "NOT_FOUND" }, "Record not found"],
    [{ category: "invalid-request", code: "REPORT_TOO_LARGE" }, "Data exceeds the read limit"],
  ] as const)("distinguishes %j", (error, expected) => {
    expect(presentError(error).title).toBe(expected);
  });
  it("does not display arbitrary transport details", () => {
    const error = { category: "server", message: "/secret/path token=private", code: "/private/path" };
    expect(presentError(error).description).not.toContain("private");
    expect(presentError(error).description).not.toContain("secret");
  });
});

it("labels known capture stages and preserves custom identifiers", () => {
  expect(technicalLabel("statewake_full")).toBe("StateWake");
  expect(technicalLabel("native_capture.persist")).toBe("Saving captured evidence");
  expect(technicalLabel("custom.source.id")).toBe("custom.source.id");
});
