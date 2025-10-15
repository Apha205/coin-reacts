/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'dark-bg': '#0B0B0F',
        'card-bg': '#141418',
        'accent': '#00FFC6',
      },
    },
  },
  plugins: [],
}