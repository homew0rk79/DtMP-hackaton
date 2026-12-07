import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

// En desarrollo, todo lo que empiece con /api se reenvía a FastAPI (uvicorn en el puerto 8000).
// Así el frontend y la API parecen el mismo sitio y no hay problemas de CORS.
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      "/api": "http://127.0.0.1:8000",
    },
  },
});
