import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        surface: { DEFAULT: "#020617", container: "#0f172a", "container-high": "#1e293b", "container-highest": "#334155" },
        "on-surface": { DEFAULT: "#f8fafc", variant: "#94a3b8" },
        primary: { DEFAULT: "#60a5fa", dim: "#3b82f6" },
        outline: { DEFAULT: "#334155" },
      },
      fontFamily: { headline: ["Space Grotesk", "sans-serif"], body: ["Inter", "sans-serif"], label: ["Space Grotesk", "sans-serif"] },
      borderRadius: { sm: "2px", DEFAULT: "4px", md: "4px", lg: "8px" },
    },
  },
  plugins: [],
};
export default config;
