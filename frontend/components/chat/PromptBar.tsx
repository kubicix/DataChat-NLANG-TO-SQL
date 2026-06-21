"use client";

import { SendHorizontal } from "lucide-react";
import { useState } from "react";

type Props = {
  onSubmit: (text: string) => void;
  busy: boolean;
  placeholder?: string;
  autoFocus?: boolean;
};

export function PromptBar({ onSubmit, busy, placeholder, autoFocus }: Props) {
  const [value, setValue] = useState("");

  const submit = () => {
    if (!value.trim() || busy) return;
    onSubmit(value);
    setValue("");
  };

  const onKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submit();
    }
  };

  return (
    <div className="glass-strong relative rounded-2xl p-2 shadow-[0_8px_60px_-12px_rgba(139,92,246,0.45)]">
      <div className="flex items-end gap-2">
        <textarea
          value={value}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={onKeyDown}
          rows={2}
          autoFocus={autoFocus}
          placeholder={placeholder ?? "Ask a question about the Chinook database..."}
          className="max-h-40 min-h-12 flex-1 resize-none bg-transparent px-3 py-2.5 text-fg placeholder:text-muted/70 focus:outline-none"
        />
        <button
          onClick={submit}
          disabled={busy || !value.trim()}
          aria-label="Send"
          className="mb-1 flex size-10 shrink-0 cursor-pointer items-center justify-center rounded-xl text-muted transition-all duration-300 hover:bg-white/10 hover:text-fg disabled:cursor-not-allowed disabled:opacity-40"
        >
          <SendHorizontal className="size-5" />
        </button>
      </div>
    </div>
  );
}
