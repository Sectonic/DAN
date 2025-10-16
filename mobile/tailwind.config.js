/** @type {import('tailwindcss').Config} */
module.exports = {
  // NOTE: Update this to include the paths to all files that contain Nativewind classes.
  content: ["./components/**/*.{js,jsx,ts,tsx}", "./app/**/*.{js,jsx,ts,tsx}"],
  presets: [require("nativewind/preset")],
  theme: {
    extend: {
      colors: {
        base: "#F7F9FA", // rgb(247,249,250)
        primary: "#4A90E2", // rgb(74,144,226)
        secondary: "#7AC7A9", // rgb(122,199,169)
        accent: "#F2B134", // rgb(242,177,52)
        textHighContrast: "#1C1E21", // rgb(28,30,33)
        supportNeutral: "#D1D9DE", // rgb(209,217,222)
        error: "#E14F4F", // rgb(225,79,79)
      },
    },
  },
  plugins: [],
}
