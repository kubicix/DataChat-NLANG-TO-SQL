"use client";

import { useEffect, useRef, useCallback } from "react";

import { useChatSocket } from "@/lib/useChatSocket";

import { AssistantMessage } from "./AssistantMessage";
import { PromptBar } from "./PromptBar";

const SUGGESTIONS = [
  "Show the top 10 customers by revenue",
  "Total sales by country",
  "Top 5 best-selling genres",
];

/** How many px from the bottom counts as "at the bottom" */
const SCROLL_THRESHOLD = 120;

export function ChatExperience() {
  const { turns, connected, busy, ask } = useChatSocket();
  const bottomRef = useRef<HTMLDivElement>(null);
  const scrollContainerRef = useRef<HTMLDivElement>(null);

  /**
   * True when the user is close enough to the bottom that we should
   * keep auto-scrolling. Flips to false the moment they scroll up.
   */
  const isAtBottom = useRef(true);
  const prevTurnsLength = useRef(0);

  // Track whether user is near the bottom
  const onScroll = useCallback(() => {
    const el = scrollContainerRef.current;
    if (!el) return;
    const distanceFromBottom = el.scrollHeight - el.scrollTop - el.clientHeight;
    isAtBottom.current = distanceFromBottom <= SCROLL_THRESHOLD;
  }, []);

  // Auto-scroll only when appropriate
  useEffect(() => {
    const newTurnAdded = turns.length > prevTurnsLength.current;
    prevTurnsLength.current = turns.length;

    // Always scroll for a brand-new user message (turn just submitted)
    const lastTurn = turns[turns.length - 1];
    const userJustSent = newTurnAdded && lastTurn?.role === "user";

    if (userJustSent || isAtBottom.current) {
      bottomRef.current?.scrollIntoView({ behavior: "smooth" });
    }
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
    <div className="mx-auto flex w-full max-w-3xl flex-1 flex-col px-4 md:px-6 overflow-hidden">
      {/* Scrollable messages area */}
      <div
        ref={scrollContainerRef}
        onScroll={onScroll}
        className="flex-1 space-y-6 py-6 overflow-y-auto"
      >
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
