import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

const apiTarget = process.env.VITE_API_PROXY || "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/health": apiTarget,
      "/stats": apiTarget,
      "/deliveries": apiTarget,
      "/ingest": apiTarget,
    },
  },
  preview: {
    port: 8080,
    proxy: {
      "/health": apiTarget,
      "/stats": apiTarget,
      "/deliveries": apiTarget,
      "/ingest": apiTarget,
    },
  },
  test: {
    environment: "jsdom",
  },
});