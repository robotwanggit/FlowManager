export type NodeStatus =
  | "PENDING"
  | "READY"
  | "RUNNING"
  | "COMPLETED"
  | "FAILED"
  | "SUSPENDED"
  | "BLOCKED"
  | "SKIPPED";

export type FlowGraphNode = {
  id: string;
  label: string;
  kind: "ACTION" | "SUBFLOW";
  status: NodeStatus;
  currentAction: string | null;
  iteration: number;
  isExpandable: boolean;
};

export type FlowGraphEdge = {
  id: string;
  sourceNodeId: string;
  targetNodeId: string;
  condition: "ANY_ONE" | "ONE_OR_MORE" | "ALL" | "LOOP";
  isLoop: boolean;
};

export type FlowGraphSubflow = {
  nodeId: string;
  childFlowRunId: string | null;
  status: NodeStatus | "RUNNING";
};

export type FlowGraphStatus = {
  flowRunId: string;
  nodes: FlowGraphNode[];
  edges: FlowGraphEdge[];
  subflows: FlowGraphSubflow[];
};
