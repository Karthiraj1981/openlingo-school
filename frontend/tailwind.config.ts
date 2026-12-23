import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          green: "#58CC02",
          greenDark: "#46A302",
          blue: "#1CB0F6",
          amber: "#FF9600",
        },
      },
    },
  },
  plugins: [],
};
export default config;
