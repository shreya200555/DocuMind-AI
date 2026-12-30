/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        ivory: '#F8F7F4',
        sidebar: '#F1F0EC',
        lavender: '#8875D9',
        lavenderSoft: '#EAE5FA',
        charcoal: '#252431',
        muted: '#898794',
      },
      fontFamily: {
        sans: ['Manrope', 'Inter', 'sans-serif'],
      },
      boxShadow: {
        soft: '0 8px 30px rgba(37, 36, 49, 0.07)',
      },
    },
  },
  plugins: [],
}
