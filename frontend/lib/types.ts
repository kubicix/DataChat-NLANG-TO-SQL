// Mirrors the backend WS event contract (features/sql_agent/events.py).

export type ResultData = {
  columns: string[];
  rows: Record<string, unknown>[];
};

export type AgentEvent =
  | { type: "thinking"; data: { text: string } }
  | { type: "schema_pruned"; data: { tables: string[] } }
  | { type: "sql_generated"; data: { sql: string } }
  | { type: "executing"; data: { sql: string } }
  | { type: "correcting"; data: { attempt: number; error: string } }
  | { type: "result"; data: ResultData }
  | { type: "summary"; data: { text: string } }
  | { type: "error"; data: { detail: string } }
  | { type: "done"; data: { attempts: number } };

export type AgentStatus =
  | "idle"
  | "thinking"
  | "executing"
  | "correcting"
  | "done"
  | "error";

export type UserTurn = { role: "user"; id: string; text: string };

export type AssistantTurn = {
  role: "assistant";
  id: string;
  status: AgentStatus;
  thinking: string;
  tables: string[];
  sql: string | null;
  result: ResultData | null;
  summary: string;
  error: string | null;
  attempts: number;
};

export type Turn = UserTurn | AssistantTurn;
