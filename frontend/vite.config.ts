import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  server: {
    // The browser talks to one address. Vite passes /api on to FastAPI.
    proxy: { '/api': 'http://127.0.0.1:8000' },
  },
})
