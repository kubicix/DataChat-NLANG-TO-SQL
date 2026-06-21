import type { MetadataRoute } from "next";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "DataChat",
    short_name: "DataChat",
    description: "Analyze your data with AI.",
    start_url: "/",
    display: "standalone",
    background_color: "#020617",
    theme_color: "#020617",
    icons: [
      { src: "/brand/logo_192.png", sizes: "192x192", type: "image/png" },
      { src: "/brand/logo_master.png", sizes: "512x512", type: "image/png" },
    ],
  };
}
