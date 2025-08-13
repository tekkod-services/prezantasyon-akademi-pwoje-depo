import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// VITE_REGISTRATION_SERVICE_URL passed via env for runtime fetch; 
// dev server proxy eases local dev
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api/registration': {
        target: process.env.VITE_REGISTRATION_SERVICE_URL || 'http://localhost:8001',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api\/registration/, '')
      }
    },
    host: true
  }
})
