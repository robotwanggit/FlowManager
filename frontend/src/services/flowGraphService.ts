import { requestJson } from "./apiClient";
import type { FlowGraphStatus } from "../graph/types";

export function getFlowGraphStatus(flowRunId: string): Promise<FlowGraphStatus> {
  return requestJson<FlowGraphStatus>(`/flow-runs/${flowRunId}/graph`).catch(() =>
    demoGraphStatus(flowRunId),
  );
}

export function mapGraphStatus(payload: FlowGraphStatus): FlowGraphStatus {
  return {
    flowRunId: payload.flowRunId,
    nodes: payload.nodes.map((node) => ({ ...node })),
    edges: payload.edges.map((edge) => ({ ...edge })),
    subflows: payload.subflows.map((subflow) => ({ ...subflow })),
  };
}

function demoGraphStatus(flowRunId: string): FlowGraphStatus {
  return {
    flowRunId,
    nodes: [
      {
        id: "entry",
        label: "Entry",
        kind: "ACTION",
        status: "COMPLETED",
        currentAction: "teardown",
        lifecyclePhase: "teardown",
        configuredCompletionSignals: ["EXIT_CODE"],
        parameters: { work_dir: "/tmp/flow/entry" },
        workDir: "/tmp/flow/entry",
        iteration: 0,
        isExpandable: false,
      },
      {
        id: "floorplan",
        label: "Floorplan",
        kind: "ACTION",
        status: "RUNNING",
        currentAction: "fire",
        lifecyclePhase: "fire",
        configuredCompletionSignals: ["RUNNER_STATUS"],
        parameters: { work_dir: "/tmp/flow/floorplan" },
        workDir: "/tmp/flow/floorplan",
        iteration: 0,
        isExpandable: false,
      },
      {
        id: "power",
        label: "Power Plan",
        kind: "ACTION",
        status: "INCOMPLETE",
        currentAction: null,
        lifecyclePhase: null,
        configuredCompletionSignals: ["OUTPUT_EXISTS"],
        parameters: {},
        workDir: null,
        iteration: 0,
        isExpandable: false,
      },
      {
        id: "timing",
        label: "Timing Analysis",
        kind: "ACTION",
        status: "SUSPENDED",
        currentAction: "report",
        lifecyclePhase: "report",
        configuredCompletionSignals: ["REPORT_CHECK"],
        parameters: { work_dir: "/tmp/flow/timing" },
        workDir: "/tmp/flow/timing",
        iteration: 2,
        isExpandable: false,
      },
      {
        id: "signoff",
        label: "Signoff",
        kind: "SUBFLOW",
        status: "PENDING",
        currentAction: null,
        lifecyclePhase: null,
        configuredCompletionSignals: [],
        parameters: {},
        workDir: null,
        iteration: 0,
        isExpandable: true,
      },
    ],
    edges: [
      {
        id: "edge-entry-floorplan",
        sourceNodeId: "entry",
        targetNodeId: "floorplan",
        condition: "ALL",
        isLoop: false,
        requiredParentCount: null,
        eligibleParentStatuses: ["COMPLETED"],
        mergeRule: {
          parentNodeIds: ["entry"],
          condition: "ALL",
          requiredParentCount: null,
          eligibleParentStatuses: ["COMPLETED"],
        },
      },
      {
        id: "edge-entry-power",
        sourceNodeId: "entry",
        targetNodeId: "power",
        condition: "ALL",
        isLoop: false,
        requiredParentCount: null,
        eligibleParentStatuses: ["COMPLETED"],
        mergeRule: {
          parentNodeIds: ["entry"],
          condition: "ALL",
          requiredParentCount: null,
          eligibleParentStatuses: ["COMPLETED"],
        },
      },
      {
        id: "edge-timing-floorplan",
        sourceNodeId: "timing",
        targetNodeId: "floorplan",
        condition: "LOOP",
        isLoop: true,
        requiredParentCount: null,
        eligibleParentStatuses: [],
      },
      {
        id: "edge-floorplan-signoff",
        sourceNodeId: "floorplan",
        targetNodeId: "signoff",
        condition: "ANY",
        isLoop: false,
        requiredParentCount: null,
        eligibleParentStatuses: ["COMPLETED"],
        mergeRule: {
          parentNodeIds: ["floorplan"],
          condition: "ANY",
          requiredParentCount: null,
          eligibleParentStatuses: ["COMPLETED"],
        },
      },
    ],
    subflows: [
      {
        nodeId: "signoff",
        childFlowRunId: null,
        status: "PENDING",
      },
    ],
  };
}
