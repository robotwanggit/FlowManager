export type NodeStatus =
  | "PENDING"
  | "READY"
  | "RUNNING"
  | "COMPLETED"
  | "FAILED"
  | "INCOMPLETE"
  | "SUSPENDED";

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
  condition: "ANY" | "ALL" | "AT_LEAST_N" | "LOOP";
  isLoop: boolean;
  requiredParentCount: number | null;
  eligibleParentStatuses: NodeStatus[];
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
