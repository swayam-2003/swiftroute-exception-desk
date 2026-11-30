import { describe, expect, it } from "vitest";
import { REASON_LABELS } from "../src/api/client";

describe("REASON_LABELS", () => {
  it("maps known exception codes", () => {
    expect(REASON_LABELS.enquiry_waiting).toBe("Customer waiting");
    expect(REASON_LABELS.delayed).toBe("Delayed");
  });
});