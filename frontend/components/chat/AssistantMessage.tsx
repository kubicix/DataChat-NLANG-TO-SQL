"use client";

import { AlertTriangle, Database, Loader2, Table2 } from "lucide-react";

import type { AssistantTurn } from "@/lib/types";

import { ResultChart } from "./ResultChart";
import { ResultTable } from "./ResultTable";
import { ThinkingLog } from "./ThinkingLog";

export function AssistantMessage({ turn }: { turn: AssistantTurn }) {
  const hasRows = (turn.result?.rows.length ?? 0) > 0;

  return (
    <div className="glass space-y-4 rounded-2xl p-4 md:p-5">
      <ThinkingLog text={turn.thinking} status={turn.status} />

      {turn.sql && (
        <div className="rounded-xl border border-white/8 bg-night-2/60">
          <div className="flex items-center gap-2 border-b border-white/8 px-3 py-2 text-xs text-muted">
            <Database className="size-3.5 text-aurora-teal" />
            <span className="font-mono uppercase tracking-wide">SQL</span>
            {turn.attempts > 0 && (
              <span className="ml-auto text-aurora-pink">
                correction #{turn.attempts}
              </span>
            )}
          </div>
          <pre className="overflow-x-auto px-3 py-3 font-mono text-[13px] leading-relaxed text-fg/90">
            {turn.sql}
          </pre>
        </div>
      )}

      {hasRows && turn.result && (
        <div className="space-y-4">
          <ResultChart result={turn.result} />
          <div className="flex items-center gap-2 text-xs text-muted">
            <Table2 className="size-3.5" />
            <span>{turn.result.rows.length} rows</span>
          </div>
          <ResultTable result={turn.result} />
        </div>
      )}

      {turn.status === "error" && turn.error && (
        <div className="flex items-start gap-2 rounded-xl border border-aurora-pink/30 bg-aurora-pink/10 px-3 py-2.5 text-sm text-aurora-pink">
          <AlertTriangle className="mt-0.5 size-4 shrink-0" />
          <span>{turn.error}</span>
        </div>
      )}

      {turn.summary && (
        <p className="leading-relaxed text-fg/95">{turn.summary}</p>
      )}

      {turn.status !== "done" && turn.status !== "error" && !turn.summary && (
        <div className="flex items-center gap-2 text-sm text-muted">
          <Loader2 className="size-4 animate-spin text-lavender" />
          <span>Preparing response...</span>
        </div>
      )}
    </div>
  );
}
