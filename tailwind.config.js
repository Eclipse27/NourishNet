/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: "class",
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./lib/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // Stitch Obsidian Telemetry Theme
        "surface-container-lowest": "#0c0e12",
        "surface-container-low": "#1a1c20",
        "surface-container": "#1e2024",
        "surface-container-high": "#282a2e",
        "surface-container-highest": "#333539",
        "surface-dim": "#111317",
        "surface": "#111317",
        "surface-bright": "#37393e",
        "surface-variant": "#333539",
        "background": "#111317",
        
        // Tactical Crimson Accents
        "primary": "#ffb3af",
        "primary-container": "#e32636",
        "on-primary-container": "#fffeff",
        "inverse-primary": "#bf0023",
        "primary-fixed": "#ffdad7",
        "primary-fixed-dim": "#ffb3af",
        "on-primary": "#68000e",
        
        // Secondary & Tertiary
        "secondary": "#ffb3b1",
        "secondary-container": "#ad0123",
        "on-secondary-container": "#ffb8b5",
        "tertiary": "#ffb3b4",
        "tertiary-container": "#c0525a",
        
        // High-Precision Monochrome & Semantic Signals
        "on-surface": "#e2e2e8",
        "on-surface-variant": "#e6bdba",
        "on-background": "#e2e2e8",
        "outline": "#ac8886",
        "outline-variant": "#5c3f3e",
        "signal-green": "#58B887",
        "signal-green-dark": "#218a45",
        "signal-amber": "#E8A943",
        "signal-red": "#E45B5B",
        "error": "#ffb4ab",
        "error-container": "#93000a",
      },
      borderRadius: {
        DEFAULT: "0.125rem",
        sm: "0.125rem",
        md: "0.25rem",
        lg: "0.25rem",
        xl: "0.5rem",
        full: "9999px",
      },
      fontFamily: {
        sans: ["Inter", "-apple-system", "BlinkMacSystemFont", "sans-serif"],
        display: ["Space Grotesk", "sans-serif"],
        mono: ["JetBrains Mono", "Space Grotesk", "monospace"],
        "headline-lg": ["Space Grotesk", "sans-serif"],
        "headline-md": ["Space Grotesk", "sans-serif"],
        "headline-sm": ["Space Grotesk", "sans-serif"],
        "label-lg": ["Space Grotesk", "sans-serif"],
        "label-md": ["Space Grotesk", "sans-serif"],
        "label-sm": ["Space Grotesk", "sans-serif"],
        "data-mono-lg": ["Space Grotesk", "monospace"],
        "data-mono-md": ["Space Grotesk", "monospace"],
        "data-mono-sm": ["Space Grotesk", "monospace"],
        "body-lg": ["Inter", "sans-serif"],
        "body-md": ["Inter", "sans-serif"],
        "body-sm": ["Inter", "sans-serif"],
      },
      spacing: {
        "space-xs": "0.25rem",
        "space-sm": "0.5rem",
        "space-md": "0.75rem",
        "space-lg": "1rem",
        "space-xl": "1.5rem",
        gutter: "0.75rem",
      },
    },
  },
  plugins: [],
};

