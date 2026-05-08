/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#08111f",
        panel: "rgba(12, 22, 38, 0.78)",
        line: "rgba(148, 163, 184, 0.18)",
        ice: "#9de7ff",
        mint: "#68f2c2",
        amber: "#ffc857"
      },
      boxShadow: {
        glow: "0 0 50px rgba(104, 242, 194, 0.14)",
        panel: "0 24px 70px rgba(0, 0, 0, 0.36)"
      }
    }
  },
  plugins: []
};
