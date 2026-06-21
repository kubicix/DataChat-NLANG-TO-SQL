---
name: datachat-frontend
description: Best practices for the DataChat Next.js frontend — App Router, React Server/Client Components, Tailwind CSS v4 (CSS-first), TypeScript, shadcn/ui, TanStack Table, Recharts, WebSocket chat streaming. Use when building or editing anything under frontend/.
---

# DataChat Frontend — Best Practices

Stack: Next.js (App Router, latest), React Server Components, TypeScript, Tailwind CSS **v4**,
shadcn/ui (Radix), TanStack Table, Recharts, Framer Motion. The frontend consumes the backend's
`WS /ws/chat` event stream and `POST /chat` / `/schema/*` endpoints.

## App Router: Server vs Client Components

- **Default to Server Components.** Fetch data on the server (`async function Page()` with `await fetch`)
  and pass it down as props. No `useState`/`useEffect`/browser APIs in Server Components.
- Add `'use client'` **only** where you need interactivity: state, effects, event handlers, browser APIs,
  or a WebSocket. Push the boundary as deep as possible — keep leaves client, keep trees server.
- The chat UI is inherently client (WebSocket + live state) → it's a Client Component island. The page shell,
  schema/table-list fetch, and static layout stay Server Components.
- Stream server data with the React `use` API + `<Suspense>`: pass a *promise* (don't `await`) into a Client
  Component and read it with `use(promise)`. For frequently-updated/polled data use a client library (SWR/react-query).

## WebSocket chat streaming

- Encapsulate the socket in a typed client hook, e.g. `useChatSocket()`, inside a `'use client'` component.
- Open in `useEffect`, parse each message to the backend's discriminated event union, append to state, and
  **always clean up** (close socket) in the effect's return.
- Model events as a TS discriminated union mirroring the backend contract:
  ```ts
  type AgentEvent =
    | { type: 'thinking'; data: { text: string } }
    | { type: 'schema_pruned'; data: { tables: string[] } }
    | { type: 'sql_generated'; data: { sql: string } }
    | { type: 'executing'; data: { sql: string } }
    | { type: 'correcting'; data: { attempt: number; error: string } }
    | { type: 'result'; data: { columns: string[]; rows: Record<string, unknown>[] } }
    | { type: 'summary'; data: { text: string } }
    | { type: 'error'; data: { detail: string } }
    | { type: 'done'; data: { attempts: number } };
  ```
  `switch (event.type)` for exhaustive, type-safe handling. Render `thinking` as a live "AI is thinking…" log,
  `result` into the table/chart, `summary` as the streamed answer.

## Tailwind CSS v4 (CSS-first — big change from v3)

- **No `tailwind.config.js`.** Configure in CSS. Import once: `@import "tailwindcss";` (replaces the old
  `@tailwind base/components/utilities` directives).
- Define design tokens with `@theme` directly in your global CSS — colors (prefer `oklch()`), fonts, breakpoints:
  ```css
  @import "tailwindcss";

  @theme {
    --color-brand-500: oklch(0.62 0.19 255);
    --font-display: "Inter", sans-serif;
    --breakpoint-3xl: 120rem;
  }
  ```
- Class-based dark mode: `@custom-variant dark (&:where(.dark, .dark *));` then toggle `.dark` on `<html>`.
- Install via the official Next.js/PostCSS path for v4 (`@tailwindcss/postcss`). Don't copy v3 setup snippets.

## TypeScript

- `strict` mode on. No `any` — use `unknown` + narrowing, or precise types. Type API responses with
  interfaces that mirror the backend Pydantic models (`ChatResponse`, `TableInfo`).
- Co-locate component prop types; export shared API types from a single `lib/types.ts`.

## Components: shadcn/ui, TanStack Table, Recharts

- **shadcn/ui**: copy-in Radix-based components (not a dependency). Tailwind v4 compatible. Compose; don't
  fork primitives. Keep them in `components/ui/`.
- **TanStack Table**: feed the `result` event's `{columns, rows}`. Build columns dynamically from the
  `columns` array (`createColumnHelper` / `ColumnDef[]`). Enable sorting/pagination/filtering client-side.
  It's headless — you render the markup, style with Tailwind.
- **Recharts**: choose chart type from the data shape (time series → line, categorical → bar, parts-of-whole →
  pie). Render charts only in Client Components. Guard against empty/one-column results.

## Project structure & conventions

- `app/` routes (Server Components by default), `components/` (client islands + `ui/`), `lib/` (api client,
  ws hook, types). Use the `@/` path alias.
- Keep `NEXT_PUBLIC_*` for browser-exposed env (e.g. `NEXT_PUBLIC_WS_URL`); never leak secrets to the client.
- Framer Motion for chat/table/chart transitions; keep animations subtle and off the critical render path.
- Accessibility: semantic elements, labelled inputs, keyboard-navigable table/controls.
- All user-facing copy in English; code, identifiers, comments in English too.
