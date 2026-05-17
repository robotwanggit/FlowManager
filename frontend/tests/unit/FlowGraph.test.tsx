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
              lifecyclePhase: "teardown",
              configuredCompletionSignals: ["EXIT_CODE"],
              parameters: { work_dir: "/tmp/flow/a" },
              workDir: "/tmp/flow/a",
              iteration: 0,
              isExpandable: false,
            },
            {
              id: "sub",
              label: "Subflow",
              kind: "SUBFLOW",
              status: "RUNNING",
              currentAction: "fire",
              lifecyclePhase: "fire",
              configuredCompletionSignals: ["REPORT_CHECK"],
              parameters: {},
              workDir: null,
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
    expect(screen.getByTitle("Lifecycle phase: fire")).toBeTruthy();
    expect(screen.getAllByText("fire")).toHaveLength(1);
    expect(screen.getByTitle("Working directory: /tmp/flow/a")).toBeTruthy();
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
              lifecyclePhase: null,
              configuredCompletionSignals: [],
              parameters: {},
              workDir: null,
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
