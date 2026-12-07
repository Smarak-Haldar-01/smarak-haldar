/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./templates/**/*.html",
    "./portfolio/**/*.py",
    "./frontend/**/*.js",
  ],
  theme: {
    extend: {
      fontFamily: {
        display: ['"Syne"', '"Space Grotesk"', 'system-ui', 'sans-serif'],
        sans: ['"Plus Jakarta Sans"', 'Inter', 'system-ui', 'sans-serif'],
        serif: ['"Instrument Serif"', 'Georgia', 'serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'monospace'],
      },
      colors: {
        obsidian: {
          950: '#020308',
          900: '#050814',
          800: '#0a1022',
          700: '#121b33',
        },
        aethereal: {
          cyan: '#22d3ee',
          indigo: '#6366f1',
          violet: '#a855f7',
          emerald: '#10b981',
          amber: '#f59e0b',
        },
      },
      boxShadow: {
        'glass-glow': '0 0 60px -15px rgba(34, 211, 238, 0.25), inset 0 1px 0 0 rgba(255, 255, 255, 0.08)',
        'card-3d': '0 25px 60px -15px rgba(0, 0, 0, 0.75), 0 0 0 1px rgba(255, 255, 255, 0.08)',
      },
    },
  },
  plugins: [],
};
