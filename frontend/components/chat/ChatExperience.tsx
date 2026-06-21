"use client";

import { useEffect, useRef } from "react";

import { useChatSocket } from "@/lib/useChatSocket";

import { AssistantMessage } from "./AssistantMessage";
import { PromptBar } from "./PromptBar";

const SUGGESTIONS = [
  "Show the top 10 customers by revenue",
  "Total sales by country",
  "Top 5 best-selling genres",
];

export function ChatExperience() {
  const { turns, connected, busy, ask } = useChatSocket();
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [turns]);

  // ---- Hero (empty) state -------------------------------------------------
  if (turns.length === 0) {
    return (
      <div className="mx-auto flex w-full max-w-3xl flex-1 flex-col items-center justify-center px-6 pb-24 text-center">
        <h1 className="font-display text-5xl font-extrabold leading-[1.05] tracking-tight text-fg/90 md:text-6xl">
          Analyze Your Data
          <br />
          with <span className="aurora-text">Artificial Intelligence</span>
        </h1>
        <p className="mt-5 max-w-xl text-balance text-muted">
          Ask in plain language; DataChat generates and runs safe SQL, then returns the
          result as a table, chart, and summary.
        </p>

        <div className="mt-9 w-full max-w-2xl">
          <PromptBar onSubmit={ask} busy={busy} autoFocus />
          <div className="mt-5 flex flex-wrap justify-center gap-2">
            {SUGGESTIONS.map((s) => (
              <button
                key={s}
                onClick={() => ask(s)}
                disabled={busy}
                className="glass cursor-pointer rounded-full px-3.5 py-1.5 text-xs text-muted transition-colors duration-300 hover:text-fg disabled:opacity-40"
              >
                {s}
              </button>
            ))}
          </div>
          <ConnectionHint connected={connected} />
        </div>
      </div>
    );
  }

  // ---- Conversation state -------------------------------------------------
  return (
    <div className="mx-auto flex w-full max-w-3xl flex-1 flex-col px-4 md:px-6">
      <div className="flex-1 space-y-6 py-6">
        {turns.map((turn) =>
          turn.role === "user" ? (
            <div key={turn.id} className="flex justify-end">
              <div className="glass-strong max-w-[80%] rounded-2xl rounded-tr-sm px-4 py-2.5 text-fg">
                {turn.text}
              </div>
            </div>
          ) : (
            <AssistantMessage key={turn.id} turn={turn} />
          ),
        )}
        <div ref={bottomRef} />
      </div>

      <div className="sticky bottom-0 z-10 bg-gradient-to-t from-night via-night/90 to-transparent pb-5 pt-3">
        <PromptBar onSubmit={ask} busy={busy} />
        <ConnectionHint connected={connected} />
      </div>
    </div>
  );
}

function ConnectionHint({ connected }: { connected: boolean }) {
  if (connected) return null;
  return (
    <p className="mt-3 text-center text-xs text-aurora-pink/80">
      Connecting to the server… Make sure the backend is running (ws://localhost:8000).
    </p>
  );
}
