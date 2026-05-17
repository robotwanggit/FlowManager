import { describe, expect, it } from "vitest";
import { statusLabel, statusStyles } from "../../src/graph/statusStyles";

describe("statusStyles", () => {
  it("matches the product node status set", () => {
    expect(Object.keys(statusStyles)).toEqual([
      "PENDING",
      "READY",
      "RUNNING",
      "COMPLETED",
      "FAILED",
      "INCOMPLETE",
      "SUSPENDED",
    ]);
    expect(statusLabel("INCOMPLETE")).toBe("Incomplete");
  });
});
