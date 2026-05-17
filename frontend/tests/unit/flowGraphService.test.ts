import { describe, expect, it } from "vitest";
import { mapGraphStatus } from "../../src/services/flowGraphService";

describe("mapGraphStatus", () => {
  it("preserves graph status payload shape", () => {
    const mapped = mapGraphStatus({
      flowRunId: "run-1",
      nodes: [
        {
          id: "node-a",
          label: "A",
          kind: "ACTION",
          status: "COMPLETED",
          currentAction: "teardown",
          lifecyclePhase: "teardown",
          configuredCompletionSignals: ["EXIT_CODE"],
          parameters: { work_dir: "/tmp/node-a" },
          workDir: "/tmp/node-a",
          iteration: 0,
          isExpandable: false,
        },
      ],
      edges: [
        {
          id: "edge-a-b",
          sourceNodeId: "a",
          targetNodeId: "b",
          condition: "ALL",
          isLoop: false,
          requiredParentCount: null,
          eligibleParentStatuses: ["COMPLETED"],
          mergeRule: {
            parentNodeIds: ["a"],
            condition: "ALL",
            requiredParentCount: null,
            eligibleParentStatuses: ["COMPLETED"],
          },
        },
      ],
      subflows: [],
    });

    expect(mapped.nodes[0].status).toBe("COMPLETED");
    expect(mapped.edges[0].condition).toBe("ALL");
    expect(mapped.edges[0].mergeRule).toEqual({
      parentNodeIds: ["a"],
      condition: "ALL",
      requiredParentCount: null,
      eligibleParentStatuses: ["COMPLETED"],
    });
  });
});
