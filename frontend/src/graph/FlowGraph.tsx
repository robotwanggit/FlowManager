import type { FlowGraphNode, FlowGraphStatus } from "./types";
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
            {node.lifecyclePhase ? (
              <p className="flow-node__phase" title={`Lifecycle phase: ${node.lifecyclePhase}`}>
                {node.lifecyclePhase}
              </p>
            ) : null}
            {node.workDir ? (
              <p className="flow-node__work-dir" title={`Working directory: ${node.workDir}`}>
                {node.workDir}
              </p>
            ) : null}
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
        <SubflowExpansion parentNode={expandedNode as FlowGraphNode} subflow={expandedSubflow} />
      ) : null}
    </div>
  );
}
