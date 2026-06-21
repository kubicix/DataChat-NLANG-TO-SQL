import { Bell, Sparkles } from "lucide-react";

import { Brand } from "./Brand";

const NAV_ITEMS = [
  { label: "Queries", active: true },
  { label: "History", active: false },
  { label: "Insights", active: false },
];

export function SiteNav() {
  return (
    <header className="relative z-20 flex items-center justify-between px-6 py-5 md:px-10">
      <Brand />

      <nav className="glass absolute left-1/2 hidden -translate-x-1/2 items-center gap-1 rounded-full px-2 py-1.5 text-sm md:flex">
        {NAV_ITEMS.map((item) => (
          <button
            key={item.label}
            className={`cursor-pointer rounded-full px-4 py-1.5 transition-colors duration-300 ${
              item.active
                ? "bg-white/10 text-fg"
                : "text-muted hover:text-fg"
            }`}
          >
            {item.label}
          </button>
        ))}
      </nav>

      <div className="flex items-center gap-3">
        <button
          aria-label="Notifications"
          className="glass flex size-9 cursor-pointer items-center justify-center rounded-full text-muted transition-colors duration-300 hover:text-fg"
        >
          <Bell className="size-4" />
        </button>
        <button className="gradient-ring flex cursor-pointer items-center gap-1.5 rounded-full px-4 py-2 text-sm font-medium text-fg transition-transform duration-300 active:scale-95">
          <Sparkles className="size-4 text-lavender" />
          Analyze
        </button>
      </div>
    </header>
  );
}
