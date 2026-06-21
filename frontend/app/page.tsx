import { AuroraBackground } from "@/components/AuroraBackground";
import { SiteNav } from "@/components/SiteNav";
import { ChatExperience } from "@/components/chat/ChatExperience";

export default function Home() {
  return (
    <div className="flex min-h-dvh flex-col">
      <AuroraBackground />
      <SiteNav />
      <main className="flex flex-1 flex-col">
        <ChatExperience />
      </main>
    </div>
  );
}
