import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// En desarrollo, Vite (puerto 5173) reenvía la API y el WebSocket a Django (puerto 8000).
// Se usa 127.0.0.1 y no localhost: en Windows Node resuelve localhost a ::1 y runserver solo escucha en IPv4.
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      '/api': 'http://127.0.0.1:8000',
      '/ws': { target: 'ws://127.0.0.1:8000', ws: true },
    },
  },
})
