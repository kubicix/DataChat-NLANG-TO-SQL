"use client";

import { SendHorizontal, Sparkles } from "lucide-react";
import { useRef, useState } from "react";

type Props = {
  onSubmit: (text: string) => void;
  busy: boolean;
  placeholder?: string;
  autoFocus?: boolean;
};

export function PromptBar({ onSubmit, busy, placeholder, autoFocus }: Props) {
  const [value, setValue] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const submit = () => {
    if (!value.trim() || busy) return;
    onSubmit(value);
    setValue("");
    // Reset textarea height
    if (textareaRef.current) textareaRef.current.style.height = "auto";
  };

  const onKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submit();
    }
  };

  const handleInput = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setValue(e.target.value);
    // Auto-grow textarea
    const ta = e.target;
    ta.style.height = "auto";
    ta.style.height = Math.min(ta.scrollHeight, 160) + "px";
  };

  const hasText = value.trim().length > 0;

  return (
    <div className="prompt-bar-wrapper relative w-full">
      {/* Outer glow ring */}
      <div className={`prompt-bar-glow ${hasText ? "active" : ""}`} />

      {/* Glass card */}
      <div className="prompt-bar relative rounded-3xl p-4 transition-all duration-300">
        {/* Textarea */}
        <textarea
          ref={textareaRef}
          value={value}
          onChange={handleInput}
          onKeyDown={onKeyDown}
          rows={2}
          autoFocus={autoFocus}
          placeholder={
            placeholder ?? "Ask anything about your data in plain language…"
          }
          className="prompt-textarea w-full resize-none bg-transparent px-1 pb-1 pt-0.5 text-[15px] leading-relaxed text-fg/95 placeholder:text-muted/55 focus:outline-none"
          style={{ minHeight: "52px", maxHeight: "160px" }}
        />

        {/* Bottom action row */}
        <div className="mt-3 flex items-center justify-between">
          {/* Left: hint */}
          <div className="flex items-center gap-1.5 text-xs text-muted/50">
            <Sparkles className="size-3.5 text-aurora-purple/60" />
            <span>DataChat · NL→SQL · Powered by AI</span>
          </div>

          {/* Right: send button */}
          <button
            onClick={submit}
            disabled={busy || !hasText}
            aria-label="Send"
            className={`prompt-send-btn flex size-10 shrink-0 items-center justify-center rounded-2xl transition-all duration-200 ${
              hasText && !busy
                ? "bg-white text-night shadow-[0_0_20px_rgba(139,92,246,0.5)] hover:scale-105 hover:shadow-[0_0_28px_rgba(139,92,246,0.7)] active:scale-95 cursor-pointer"
                : "cursor-not-allowed bg-white/[0.08] text-muted/40"
            }`}
          >
            {busy ? (
              <span className="block size-4 animate-spin rounded-full border-2 border-muted/30 border-t-aurora-purple" />
            ) : (
              <SendHorizontal className="size-4" />
            )}
          </button>
        </div>
      </div>
    </div>
  );
}
