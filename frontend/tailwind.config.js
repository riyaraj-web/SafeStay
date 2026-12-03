/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: 'class',
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    container: { 
      center: true, 
      padding: '1.25rem', 
      screens: { '2xl': '1280px' } 
    },
    extend: {
      fontFamily: {
        heading: ['"Plus Jakarta Sans"', 'system-ui', 'sans-serif'],
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      colors: {
        brand: {
          50: '#f2fcfb',
          100: '#e3f7f5',
          200: '#c8eeec',
          300: '#9de0dc',
          400: '#6bcac5',
          500: '#41b0aa',
          600: '#2f948f',
          700: '#2c7a76',
          800: '#29615e',
          900: '#264f4d',
          950: '#12302f',
        },
        accent: {
          50: '#fff8eb',
          100: '#feedc6',
          200: '#fcd98a',
          300: '#f9c04e',
          400: '#f6a924',
          500: '#e8890b',
          600: '#c76a07',
        },
      },
      borderRadius: { 
        '2xl': '1rem', 
        '3xl': '1.5rem' 
      },
      boxShadow: {
        soft: '0 1px 2px rgb(15 63 61 / 0.06), 0 8px 24px -8px rgb(15 63 61 / 0.12)',
        lift: '0 2px 4px rgb(15 63 61 / 0.08), 0 20px 40px -12px rgb(15 63 61 / 0.25)',
      },
    },
  },
  plugins: [],
}
