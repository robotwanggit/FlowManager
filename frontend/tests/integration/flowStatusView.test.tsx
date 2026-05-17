import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { FlowStatusPage } from "../../src/flows/FlowStatusPage";

describe("FlowStatusPage", () => {
  it("loads a flow run graph", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: true,
        json: async () => ({
          flowRunId: "run-1",
          nodes: [],
          edges: [],
          subflows: [],
        }),
      })),
    );

    render(<FlowStatusPage flowRunId="run-1" />);
    expect(await screen.findByText("Flow Run run-1")).toBeTruthy();
  });
});
