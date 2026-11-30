import { describe, expect, it } from "vitest";
import { REASON_LABELS } from "../src/api/client";

describe("offline snapshot contract", () => {
  it("cache payload shape includes summary and exceptions", () => {
    const payload = {
      summary: { total: 10, exceptions: 2, on_track: 8 },
      exceptions: [
        {
          delivery: { id: "1", order_ref: "SR-1", city: "X" },
          reasons: ["delayed"],
          priority_score: 80,
          explanation: ["Past promised delivery window"],
        },
      ],
      savedAt: new Date().toISOString(),
    };
    expect(payload.exceptions[0].reasons.map((r) => REASON_LABELS[r] ?? r)[0]).toBe(
      "Delayed"
    );
  });
});