/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
        serif: ['Playfair Display', 'serif'],
      },
      colors: {
        marble: {
          50: '#FBFBF9',
          100: '#F4F4F0',
          200: '#EAE8E3',
          300: '#D5D2C8',
        },
        charcoal: {
          800: '#2C2C2C',
          900: '#1A1A1A',
        },
        gold: {
          DEFAULT: '#C5A059',
          dark: '#A68446',
        }
      },
      boxShadow: {
        'neo': '0 4px 20px -2px rgba(0, 0, 0, 0.05)',
        'neo-inner': 'inset 0 2px 4px 0 rgba(0, 0, 0, 0.02)',
      }
    },
  },
  plugins: [],
}