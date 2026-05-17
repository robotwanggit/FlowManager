import type { FlowGraphNode, FlowGraphSubflow } from "./types";
import { statusLabel } from "./statusStyles";

type Props = {
  parentNode: FlowGraphNode;
  subflow: FlowGraphSubflow;
};

export function SubflowExpansion({ parentNode, subflow }: Props) {
  return (
    <section className="subflow-expansion" aria-label={`${parentNode.label} subflow`}>
      <header>
        <h2>{parentNode.label}</h2>
        <span>{statusLabel(parentNode.status)}</span>
      </header>
      <dl>
        <dt>Node</dt>
        <dd>{subflow.nodeId}</dd>
        <dt>Child run</dt>
        <dd>{subflow.childFlowRunId ?? "Not started"}</dd>
      </dl>
    </section>
  );
}
