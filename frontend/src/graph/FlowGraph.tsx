import type { FlowGraphStatus } from "./types";
import { statusLabel } from "./statusStyles";
import { SubflowExpansion } from "./SubflowExpansion";

type Props = {
  graph: FlowGraphStatus;
  expandedNodeId?: string | null;
};

export function FlowGraph({ graph, expandedNodeId = null }: Props) {
  const expandedNode = graph.nodes.find((node) => node.id === expandedNodeId);
  const expandedSubflow = graph.subflows.find((subflow) => subflow.nodeId === expandedNodeId);

  return (
    <div className="flow-graph" data-flow-run-id={graph.flowRunId}>
      <div className="flow-graph__nodes">
        {graph.nodes.map((node) => (
          <article key={node.id} className={`flow-node flow-node--${node.status.toLowerCase()}`}>
            <header>
              <strong>{node.label}</strong>
              <span>{statusLabel(node.status)}</span>
            </header>
            {node.currentAction ? <p>{node.currentAction}</p> : null}
            {node.iteration > 0 ? <p>Iteration {node.iteration}</p> : null}
          </article>
        ))}
      </div>
      <ul className="flow-graph__edges" aria-label="Dependencies">
        {graph.edges.map((edge) => (
          <li key={edge.id} className={edge.isLoop ? "edge edge--loop" : "edge"}>
            {edge.sourceNodeId} to {edge.targetNodeId} · {edge.condition}
          </li>
        ))}
      </ul>
      {expandedNode && expandedSubflow ? (
        <SubflowExpansion parentNode={expandedNode} subflow={expandedSubflow} />
      ) : null}
    </div>
  );
}
