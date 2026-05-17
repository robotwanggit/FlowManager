import type { NodeStatus } from "./types";

export type StatusStyle = {
  label: string;
  className: string;
};

export const statusStyles: Record<NodeStatus, StatusStyle> = {
  PENDING: { label: "Pending", className: "status status-pending" },
  READY: { label: "Ready", className: "status status-ready" },
  RUNNING: { label: "Running", className: "status status-running" },
  COMPLETED: { label: "Completed", className: "status status-completed" },
  FAILED: { label: "Failed", className: "status status-failed" },
  INCOMPLETE: { label: "Incomplete", className: "status status-incomplete" },
  SUSPENDED: { label: "Suspended", className: "status status-suspended" },
};

export function statusLabel(status: NodeStatus): string {
  return statusStyles[status].label;
}
