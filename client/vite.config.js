import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'path';

// ⚡ Vite config avec polyfill "process" pour éviter l'écran blanc
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '~': path.resolve(__dirname, 'src'),
      process: 'process/browser',
    },
  },
  define: {
    'process.env': {}, // ✅ empêche "process is not defined"
  },
});
