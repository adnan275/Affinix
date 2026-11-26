/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        dark: {
          950: '#09090b',
          900: '#111116',
          850: '#16161d',
          800: '#1e1e28',
          700: '#2a2a38',
        },
        racing: {
          DEFAULT: '#E4002B',
          hover: '#C80026',
          dark: '#99001D',
          light: '#FEE2E2',
        }
      }
    },
  },
  plugins: [],
}
