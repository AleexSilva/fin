import type { ReactNode } from "react";

/** Titled terminal-style panel; each dashboard slot renders one. */
export function Panel({
  id,
  title,
  className = "",
  children,
}: {
  id: string;
  title: string;
  className?: string;
  children?: ReactNode;
}) {
  return (
    <section
      data-panel={id}
      className={`flex min-h-0 flex-col border border-border bg-panel ${className}`}
    >
      <h2 className="border-b border-border px-3 py-1 text-[11px] font-semibold uppercase tracking-wider text-muted">
        {title}
      </h2>
      <div className="min-h-0 flex-1 overflow-auto p-2">{children}</div>
    </section>
  );
}
