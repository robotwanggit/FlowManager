import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { FlowGraph } from "../../src/graph/FlowGraph";

describe("FlowGraph", () => {
  it("renders node statuses, dependency labels, loop edges, and subflow expansion", () => {
    render(
      <FlowGraph
        expandedNodeId="sub"
        graph={{
          flowRunId: "run-1",
          nodes: [
            {
              id: "a",
              label: "A",
              kind: "ACTION",
              status: "COMPLETED",
              currentAction: "teardown",
              iteration: 0,
              isExpandable: false,
            },
            {
              id: "sub",
              label: "Subflow",
              kind: "SUBFLOW",
              status: "RUNNING",
              currentAction: "fire",
              iteration: 1,
              isExpandable: true,
            },
          ],
          edges: [
            {
              id: "edge-a-sub",
              sourceNodeId: "a",
              targetNodeId: "sub",
              condition: "ALL",
              isLoop: true,
              requiredParentCount: null,
              eligibleParentStatuses: ["COMPLETED"],
            },
          ],
          subflows: [{ nodeId: "sub", childFlowRunId: "child-run", status: "RUNNING" }],
        }}
      />,
    );

    expect(screen.getByText("Completed")).toBeTruthy();
    expect(screen.getByText(/a to sub/)).toBeTruthy();
    expect(screen.getByLabelText("Subflow subflow")).toBeTruthy();
  });

  it("renders incomplete nodes with the incomplete visual state class", () => {
    render(
      <FlowGraph
        graph={{
          flowRunId: "run-incomplete",
          nodes: [
            {
              id: "incomplete",
              label: "Incomplete node",
              kind: "ACTION",
              status: "INCOMPLETE",
              currentAction: null,
              iteration: 0,
              isExpandable: false,
            },
          ],
          edges: [],
          subflows: [],
        }}
      />,
    );

    const node = screen.getByText("Incomplete node").closest(".flow-node");
    expect(node?.className).toContain("flow-node--incomplete");
  });
});
