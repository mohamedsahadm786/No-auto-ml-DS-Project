import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    // `npm run dev` talks to the backend started with `uvicorn api:app --port 8000`
    proxy: { '/api': 'http://127.0.0.1:8000' },
  },
})
