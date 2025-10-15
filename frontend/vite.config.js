import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";
import path from "path";

/* =========================================================
   ⚙️ Configuration Vite pour DeliceGo
   ---------------------------------------------------------
   - Supporte les variables d’environnement (.env)
   - Proxy vers le backend FastAPI (dev uniquement)
   - Alias "@/..." → src/
   - Compatible build production OVH
   ========================================================= */
export default defineConfig(({ mode }) => {
  // 🔹 Chargement des variables d’environnement
  const env = loadEnv(mode, process.cwd(), "");
  const backendUrl = env.VITE_API_URL || "http://127.0.0.1:8000";

  return {
    plugins: [react()],
    resolve: {
      alias: {
        "@": path.resolve(__dirname, "src"),
      },
    },
    server: {
      host: "0.0.0.0",
      port: 5173,
      strictPort: true,
      proxy: {
        // Proxy des appels API vers le backend FastAPI (en dev)
        "/api": {
          target: backendUrl,
          changeOrigin: true,
          secure: false,
        },
        // Proxy des dashboards Dash/Plotly (si utilisés)
        "/dashboard": {
          target: backendUrl,
          changeOrigin: true,
          secure: false,
        },
      },
    },
    build: {
      outDir: "dist",
      sourcemap: false,
      chunkSizeWarningLimit: 1000,
    },
    preview: {
      port: 4173,
      proxy: {
        "/api": {
          target: backendUrl,
          changeOrigin: true,
          secure: false,
        },
      },
    },
  };
});
