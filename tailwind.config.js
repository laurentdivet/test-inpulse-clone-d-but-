/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}", // inclut tous tes fichiers React
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: "#2563eb", // Bleu principal (Inpulse mais un peu plus marqué)
          light: "#3b82f6",   // Variante claire
          dark: "#1e40af",    // Variante foncée
        },
        secondary: {
          DEFAULT: "#10b981", // Vert doux (accents, succès)
        },
        danger: {
          DEFAULT: "#ef4444", // Rouge (erreurs)
        },
        neutral: {
          light: "#f3f4f6",
          DEFAULT: "#9ca3af",
          dark: "#374151",
        },
      },
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui"], // police moderne
      },
      borderRadius: {
        xl: "1rem",
        "2xl": "1.5rem",
      },
    },
  },
  plugins: [],
};
