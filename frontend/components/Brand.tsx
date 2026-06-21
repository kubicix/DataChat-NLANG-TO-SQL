import Image from "next/image";

export function Brand({ size = 30 }: { size?: number }) {
  return (
    <div className="flex items-center gap-2.5">
      <Image
        src="/brand/logo_master.png"
        alt="DataChat"
        width={size}
        height={size}
        priority
        className="drop-shadow-[0_0_12px_rgba(139,92,246,0.45)]"
      />
      <span className="font-display text-lg font-bold tracking-tight text-fg">
        DataChat
      </span>
    </div>
  );
}
