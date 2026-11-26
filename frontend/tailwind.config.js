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
          900: '#121217',
          850: '#18181f',
          800: '#22222b',
          700: '#2f2f3d',
        },
        brand: {
          500: '#6366f1',
          600: '#4f46e5',
          cyan: '#06b6d4',
          emerald: '#10b981',
          amber: '#f59e0b'
        }
      }
    },
  },
  plugins: [],
}
