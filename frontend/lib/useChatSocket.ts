"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import type { AgentEvent, AssistantTurn, Turn } from "./types";

const WS_URL =
  process.env.NEXT_PUBLIC_WS_URL ?? "ws://localhost:8000/ws/chat";

function newId(): string {
  return Math.random().toString(36).slice(2);
}

function emptyAssistant(): AssistantTurn {
  return {
    role: "assistant",
    id: newId(),
    status: "thinking",
    thinking: "",
    tables: [],
    sql: null,
    result: null,
    summary: "",
    error: null,
    attempts: 0,
  };
}

/** Applies one streamed agent event to the in-progress assistant turn. */
function reduceTurn(turn: AssistantTurn, ev: AgentEvent): AssistantTurn {
  switch (ev.type) {
    case "thinking":
      return { ...turn, status: "thinking", thinking: turn.thinking + ev.data.text };
    case "schema_pruned":
      return { ...turn, tables: ev.data.tables };
    case "sql_generated":
      return { ...turn, sql: ev.data.sql };
    case "executing":
      return { ...turn, status: "executing", sql: ev.data.sql };
    case "correcting":
      return { ...turn, status: "correcting", attempts: ev.data.attempt };
    case "result":
      return { ...turn, result: ev.data };
    case "summary":
      return { ...turn, status: "done", summary: turn.summary + ev.data.text };
    case "error":
      return { ...turn, status: "error", error: ev.data.detail };
    case "done":
      return {
        ...turn,
        status: turn.status === "error" ? "error" : "done",
        attempts: ev.data.attempts,
      };
    default:
      return turn;
  }
}

export function useChatSocket() {
  const [turns, setTurns] = useState<Turn[]>([]);
  const [connected, setConnected] = useState(false);
  const [busy, setBusy] = useState(false);
  const socketRef = useRef<WebSocket | null>(null);
  const activeIdRef = useRef<string | null>(null);

  useEffect(() => {
    const socket = new WebSocket(WS_URL);
    socketRef.current = socket;

    socket.onopen = () => setConnected(true);
    socket.onclose = () => setConnected(false);
    socket.onmessage = (e) => {
      const ev = JSON.parse(e.data) as AgentEvent;
      const activeId = activeIdRef.current;
      if (!activeId) return;
      setTurns((prev) =>
        prev.map((t) =>
          t.role === "assistant" && t.id === activeId ? reduceTurn(t, ev) : t,
        ),
      );
      if (ev.type === "done" || ev.type === "error") {
        activeIdRef.current = null;
        setBusy(false);
      }
    };

    return () => socket.close();
  }, []);

  const ask = useCallback((question: string) => {
    const text = question.trim();
    const socket = socketRef.current;
    if (!text || !socket || socket.readyState !== WebSocket.OPEN) return;

    const assistant = emptyAssistant();
    activeIdRef.current = assistant.id;
    setBusy(true);
    setTurns((prev) => [
      ...prev,
      { role: "user", id: newId(), text },
      assistant,
    ]);
    socket.send(JSON.stringify({ question: text }));
  }, []);

  return { turns, connected, busy, ask };
}
