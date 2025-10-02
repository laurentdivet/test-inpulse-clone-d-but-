import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  optimizeDeps: {
    exclude: ['chunk-OD77IZJ6']  // on force Vite à ignorer ce fichier fantôme
  }
})
