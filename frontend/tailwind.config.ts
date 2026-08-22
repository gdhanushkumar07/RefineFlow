import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        cream: {
          base: "#F6F3EC",
          surface: "#FAF8F4",
          card: "#FFFFFF",
          elevated: "#FFFFFF",
          muted: "#EDE8DF",
        },
        warm: {
          border: "#DDD8CE",
          subtle: "#EAE5DC",
          divider: "#ECE8E0",
        },
        ink: {
          primary: "#111111",
          body: "#2A2723",
          secondary: "#66615A",
          muted: "#8C867D",
        },
        gold: {
          DEFAULT: "#B48C36",
          light: "#DFBF6D",
          soft: "#F8F3E5",
          dark: "#8C6A1E",
          border: "#DBC68F",
        },
        // Dark Console Tokens (Only for the One Dark Console element)
        console: {
          base: "#0B0E14",
          surface: "#11151F",
          card: "#171C28",
          border: "#232A3B",
          text: "#E2E8F0",
          muted: "#7A889E",
          cyan: "#38BDF8",
        },
        accent: {
          emerald: "#15803D",
          emeraldBg: "#E8F5EC",
          emeraldBorder: "#A3D9B5",
          rose: "#BE123C",
          roseBg: "#FDF0F2",
          roseBorder: "#F4B3BE",
          blue: "#1D4ED8",
          blueBg: "#EEF4FF",
          blueBorder: "#B5CEFB",
        },
      },
      fontFamily: {
        sans: ["var(--font-sans)", "Plus Jakarta Sans", "-apple-system", "sans-serif"],
        serif: ["var(--font-serif)", "Playfair Display", "Georgia", "serif"],
        mono: ["var(--font-mono)", "JetBrains Mono", "monospace"],
      },
      boxShadow: {
        subtle: "0 1px 3px rgba(0, 0, 0, 0.04), 0 4px 12px rgba(0, 0, 0, 0.02)",
        card: "0 2px 8px rgba(0, 0, 0, 0.04), 0 12px 28px rgba(0, 0, 0, 0.03)",
        elevated: "0 4px 16px rgba(0, 0, 0, 0.06), 0 20px 48px rgba(0, 0, 0, 0.04)",
        console: "0 25px 60px rgba(0, 0, 0, 0.25)",
      },
    },
  },
  plugins: [],
};
export default config;
