import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { FlowGraph } from "../../src/graph/FlowGraph";
import type { FlowGraphStatus, NodeStatus } from "../../src/graph/types";

describe("status identification", () => {
  it("renders key statuses for a 100-node graph", () => {
    const statuses: NodeStatus[] = ["FAILED", "RUNNING", "INCOMPLETE", "COMPLETED", "SUSPENDED"];
    const graph: FlowGraphStatus = {
      flowRunId: "run-100",
      nodes: Array.from({ length: 100 }, (_, index) => ({
        id: `n${index}`,
        label: `Node ${index}`,
        kind: "ACTION",
        status: statuses[index % statuses.length],
        currentAction: null,
        iteration: 0,
        isExpandable: false,
      })),
      edges: [],
      subflows: [],
    };

    render(<FlowGraph graph={graph} />);
    for (const label of ["Failed", "Running", "Incomplete", "Completed", "Suspended"]) {
      expect(screen.getAllByText(label).length).toBeGreaterThan(0);
    }
  });
});
