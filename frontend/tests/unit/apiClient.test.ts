import { describe, expect, it, vi } from "vitest";
import { ApiClientError, requestJson } from "../../src/services/apiClient";

describe("requestJson", () => {
  it("throws typed API errors", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: false,
        json: async () => ({
          error: { code: "VALIDATION_ERROR", message: "Invalid", details: {} },
        }),
      })),
    );

    await expect(requestJson("/bad")).rejects.toBeInstanceOf(ApiClientError);
  });
});
