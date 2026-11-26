/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        polar: {
          50: '#FFFFFF',
          100: '#F8FAFC',
          200: '#F1F5F9',
        },
        glacier: {
          100: '#EFF4F9',
          200: '#E2E8F0',
          300: '#CBD5E1',
          400: '#94A3B8',
          500: '#64748B',
          700: '#334155',
          800: '#1E293B',
          900: '#0F172A',
        },
        racing: {
          DEFAULT: '#E4002B',
          hover: '#C80026',
          light: '#FEE2E2',
          border: 'rgba(228, 0, 43, 0.25)',
        }
      }
    },
  },
  plugins: [],
}
