import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig(({ mode }) => {
  // Server-side only env vars (never exposed to browser bundles; do NOT use VITE_ for secrets).
  const env = loadEnv(mode, process.cwd(), "");
  const backendUrl = env.TECHASSIST_BACKEND_URL || process.env.TECHASSIST_BACKEND_URL || "http://127.0.0.1:8000";
  const apiKey = env.TECHASSIST_API_KEY || process.env.TECHASSIST_API_KEY || "";

  return {
    plugins: [react(), tailwindcss()],
    server: {
      port: 5173,
      strictPort: true,
      proxy: {
        "/api": {
          target: backendUrl,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/api/, ""),
          headers: apiKey ? { "X-API-Key": apiKey } : undefined,
        },
      },
    },
    preview: {
      port: 4173,
      strictPort: true,
      proxy: {
        "/api": {
          target: backendUrl,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/api/, ""),
          headers: apiKey ? { "X-API-Key": apiKey } : undefined,
        },
      },
    },
    build: {
      outDir: "dist",
      sourcemap: false,
    },
  };
});
