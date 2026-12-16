/** @type {import('tailwindcss').Config} */
// Design tokens from the "v3 · Engineering" design (technical-report style).
module.exports = {
  content: ['./app/**/*.{ts,tsx}', './components/**/*.{ts,tsx}', './lib/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        paper: '#F6F6F3',
        ink: '#111418',
        ink2: '#2E3338',
        muted: '#4B5158',
        faint: '#6B7178',
        rule: '#DADBD5',
        rule2: '#E2E3DE',
        well: '#F0F0EC',
        safe: '#0F766E',
        safebg: '#E6F2F0',
        urgent: '#E8590C',
        urgenttext: '#B8460A',
        urgentbg: '#FDF1E8',
        base: '#8A9096',
        side: '#111418',
      },
      fontFamily: {
        sans: ['"IBM Plex Sans"', 'system-ui', 'sans-serif'],
        mono: ['"IBM Plex Mono"', 'ui-monospace', 'monospace'],
        serif: ['"IBM Plex Serif"', 'Georgia', 'serif'],
      },
      borderRadius: { DEFAULT: '0px', btn: '6px' },
      maxWidth: { page: '1280px' },
    },
  },
  plugins: [],
};
