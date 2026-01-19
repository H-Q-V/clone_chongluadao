export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx,vue}",
  ],
  theme: {
    extend: {
      backgroundImage: {
        'primary-dark': "linear-gradient(to bottom, rgb(15, 52, 61), rgba(15, 52, 61, 0.8), rgba(15, 52, 61, 0.7), rgba(15, 52, 61, 0.5))",

      },
      colors: {
        primary: {
          button_color_header: '#23B56C',
          dark_header: '#0F343D',
        },
      },
    },
  },
  plugins: [],
}
