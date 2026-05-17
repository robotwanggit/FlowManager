import { FlowStatusPage } from "./FlowStatusPage";

export function App() {
  const flowRunId = new URLSearchParams(window.location.search).get("flowRunId") ?? "run-demo";
  return <FlowStatusPage flowRunId={flowRunId} />;
}
