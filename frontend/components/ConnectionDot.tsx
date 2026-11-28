import type { ConnectionStatus } from "@/lib/types";

const STYLES: Record<ConnectionStatus, { color: string; label: string }> = {
  connected: { color: "bg-up", label: "Connected" },
  reconnecting: { color: "bg-accent", label: "Reconnecting" },
  disconnected: { color: "bg-down", label: "Disconnected" },
};

/** Green / yellow / red dot showing the SSE connection state. */
export function ConnectionDot({ status }: { status: ConnectionStatus }) {
  const { color, label } = STYLES[status];
  return (
    <span className="flex items-center gap-1.5 text-xs text-muted">
      <span
        role="status"
        aria-label={label}
        data-status={status}
        className={`h-2.5 w-2.5 rounded-full ${color}`}
      />
      {label}
    </span>
  );
}
