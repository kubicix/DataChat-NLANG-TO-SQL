/** Fixed cosmic backdrop: deep night, dot grid, drifting aurora wave, faint stars. */
export function AuroraBackground() {
  return (
    <div aria-hidden className="pointer-events-none fixed inset-0 -z-10 overflow-hidden bg-night">
      <div className="dot-grid absolute inset-0 opacity-70" />
      <div className="aurora-wave" />
      <div
        className="absolute inset-0 opacity-50"
        style={{
          backgroundImage:
            "radial-gradient(1px 1px at 20% 30%, rgba(255,255,255,0.5), transparent), radial-gradient(1px 1px at 70% 20%, rgba(255,255,255,0.35), transparent), radial-gradient(1px 1px at 50% 60%, rgba(255,255,255,0.3), transparent), radial-gradient(1px 1px at 85% 45%, rgba(255,255,255,0.4), transparent)",
        }}
      />
      <div className="absolute inset-x-0 top-0 h-40 bg-gradient-to-b from-night to-transparent" />
    </div>
  );
}
