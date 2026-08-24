/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Single accent — deep institutional blue
        accent: {
          DEFAULT: '#1d4ed8',
          50:  '#eff6ff',
          100: '#dbeafe',
          200: '#bfdbfe',
          500: '#1d4ed8',
          600: '#1e40af',
          700: '#1e3a8a',
        },
        // Ink — text and surface scale
        ink: {
          950: '#060a0f',
          900: '#0d1117',
          800: '#161b22',
          700: '#24292f',
          600: '#32383f',
          500: '#57606a',
          400: '#8b949e',
          300: '#b1bac4',
          200: '#d8dee4',
          150: '#e8ecf0',
          100: '#f0f3f6',
          50:  '#f6f8fa',
        },
        // Financial positive / negative
        pos: { DEFAULT: '#1a7f37', light: '#dafbe1', muted: '#2da44e', text: '#116329' },
        neg: { DEFAULT: '#cf222e', light: '#ffebe9', muted: '#e5534b', text: '#82071e' },
        // Sidebar
        sidebar: { DEFAULT: '#0d1117', border: '#21262d', hover: '#1c2128' },
      },
      fontFamily: {
        sans: ['"Inter"', '"Segoe UI"', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['"SF Mono"', '"JetBrains Mono"', '"Fira Code"', 'monospace'],
      },
      fontSize: {
        '2xs': ['0.65rem', { lineHeight: '1rem', letterSpacing: '0.04em' }],
        'xs':  ['0.75rem', { lineHeight: '1.125rem' }],
        'sm':  ['0.8125rem', { lineHeight: '1.25rem' }],
        'base':['0.875rem', { lineHeight: '1.5rem' }],
      },
      letterSpacing: {
        tighter: '-0.02em',
        tight:   '-0.01em',
      },
      borderRadius: {
        none: '0',
        sm:   '2px',
        DEFAULT: '3px',
        md:   '5px',
        lg:   '6px',
        xl:   '8px',
        full: '9999px',
      },
      boxShadow: {
        card:  '0 1px 3px 0 rgb(0 0 0 / .06), 0 0 0 1px rgb(0 0 0 / .04)',
        panel: '0 4px 12px 0 rgb(0 0 0 / .08), 0 0 0 1px rgb(0 0 0 / .05)',
        input: '0 1px 2px 0 rgb(0 0 0 / .04)',
        focus: '0 0 0 3px rgb(29 78 216 / .12)',
      },
      spacing: {
        '4.5': '1.125rem',
        '5.5': '1.375rem',
        '13':  '3.25rem',
        '15':  '3.75rem',
        '18':  '4.5rem',
      },
    },
  },
  plugins: [],
}

// Made with Bob
