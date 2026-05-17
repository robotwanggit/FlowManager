import { useEffect, useState } from "react";
import { FlowGraph } from "../graph/FlowGraph";
import type { FlowGraphStatus } from "../graph/types";
import { getFlowGraphStatus } from "../services/flowGraphService";

type Props = {
  flowRunId: string;
};

export function FlowStatusPage({ flowRunId }: Props) {
  const [graph, setGraph] = useState<FlowGraphStatus | null>(null);
  const [expandedNodeId, setExpandedNodeId] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    getFlowGraphStatus(flowRunId).then((payload) => {
      if (active) setGraph(payload);
    });
    return () => {
      active = false;
    };
  }, [flowRunId]);

  if (!graph) {
    return <main className="flow-status">Loading</main>;
  }

  const firstExpandable = graph.nodes.find((node) => node.isExpandable);

  return (
    <main className="flow-status">
      <header>
        <h1>Flow Run {graph.flowRunId}</h1>
        {firstExpandable ? (
          <button type="button" onClick={() => setExpandedNodeId(firstExpandable.id)}>
            Expand {firstExpandable.label}
          </button>
        ) : null}
      </header>
      <FlowGraph graph={graph} expandedNodeId={expandedNodeId} />
    </main>
  );
}
