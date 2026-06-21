"use client";

import { ChevronDown, Brain } from "lucide-react";
import { useState } from "react";

import type { AgentStatus } from "@/lib/types";

const STATUS_LABEL: Record<AgentStatus, string> = {
  idle: "Getting ready",
  thinking: "The AI is thinking and planning its SQL strategy...",
  executing: "Running the query against the database...",
  correcting: "Error caught — correcting the query...",
  done: "Thinking complete",
  error: "Something went wrong",
};

export function ThinkingLog({ text, status }: { text: string; status: AgentStatus }) {
  const live = status === "thinking" || status === "executing" || status === "correcting";
  const [open, setOpen] = useState(true);

  if (!text && !live) return null;
  const lines = text.split("\n").filter(Boolean);

  return (
    <div className="rounded-xl border border-white/8 bg-white/[0.02]">
      <button
        onClick={() => setOpen((o) => !o)}
        className="flex w-full cursor-pointer items-center gap-2 px-3 py-2 text-left"
      >
        <Brain className={`size-4 text-lavender ${live ? "animate-pulse" : ""}`} />
        <span className="flex-1 text-sm text-muted">{STATUS_LABEL[status]}</span>
        <ChevronDown
          className={`size-4 text-muted transition-transform duration-300 ${open ? "" : "-rotate-90"}`}
        />
      </button>

      {open && lines.length > 0 && (
        <div className="max-h-52 overflow-y-auto border-t border-white/8 px-3 py-2 font-mono text-xs leading-relaxed text-lavender/75">
          {lines.map((line, i) => (
            <p key={i} className="line-in">
              <span className="mr-2 text-aurora-purple/50">›</span>
              {line}
            </p>
          ))}
        </div>
      )}
    </div>
  );
}
