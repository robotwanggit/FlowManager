export type NodeStatus =
  | "PENDING"
  | "READY"
  | "RUNNING"
  | "COMPLETED"
  | "FAILED"
  | "INCOMPLETE"
  | "SUSPENDED";

export type LifecyclePhase = "setup" | "prepare" | "fire" | "report" | "teardown" | null;

export type FlowGraphNode = {
  id: string;
  label: string;
  kind: "ACTION" | "SUBFLOW";
  status: NodeStatus;
  currentAction: string | null;
  lifecyclePhase: LifecyclePhase;
  configuredCompletionSignals: string[];
  parameters: Record<string, unknown>;
  workDir: string | null;
  iteration: number;
  isExpandable: boolean;
};

type FlowGraphNodeDetails = Pick<
  FlowGraphNode,
  "lifecyclePhase" | "configuredCompletionSignals" | "parameters" | "workDir"
>;

export type FlowGraphNodePayload = Omit<FlowGraphNode, keyof FlowGraphNodeDetails> &
  Partial<FlowGraphNodeDetails>;

export type FlowGraphEdge = {
  id: string;
  sourceNodeId: string;
  targetNodeId: string;
  condition: "ANY" | "ALL" | "AT_LEAST_N" | "LOOP";
  isLoop: boolean;
  requiredParentCount: number | null;
  eligibleParentStatuses: NodeStatus[];
  mergeRule?: {
    parentNodeIds: string[];
    condition: "ANY" | "ALL" | "AT_LEAST_N";
    requiredParentCount: number | null;
    eligibleParentStatuses: NodeStatus[];
  };
};

export type FlowGraphSubflow = {
  nodeId: string;
  childFlowRunId: string | null;
  status: NodeStatus | "RUNNING";
};

export type FlowGraphStatus = {
  flowRunId: string;
  nodes: FlowGraphNodePayload[];
  edges: FlowGraphEdge[];
  subflows: FlowGraphSubflow[];
};
