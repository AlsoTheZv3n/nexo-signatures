import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        surface: {
          DEFAULT: "#020617",       // slate-950
          container: "#0f172a",     // slate-900
          "container-high": "#1e293b", // slate-800
          "container-highest": "#334155", // slate-700
          bright: "#37393d",
        },
        "on-surface": {
          DEFAULT: "#f8fafc",       // slate-50
          variant: "#94a3b8",       // slate-400
        },
        primary: {
          DEFAULT: "#60a5fa",       // blue-400
          container: "#0066ff",
          dim: "#3b82f6",
        },
        secondary: "#94a3b8",       // slate-400
        outline: {
          DEFAULT: "#334155",       // slate-700
          variant: "#1e293b",       // slate-800
        },
      },
      fontFamily: {
        headline: ["Space Grotesk", "sans-serif"],
        body: ["Inter", "sans-serif"],
        label: ["Space Grotesk", "sans-serif"],
      },
      borderRadius: {
        none: "0px",
        sm: "2px",
        DEFAULT: "4px",
        md: "4px",
        lg: "8px",
      },
    },
  },
  plugins: [],
};

export default config;
