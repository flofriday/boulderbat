import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import { sentryVitePlugin } from '@sentry/bundler-plugins/vite'
import path from 'path'

export default defineConfig(({ command }) => ({
  plugins: [
    react(),
    tailwindcss(),
    command === 'build' && process.env.SENTRY_AUTH_TOKEN
      ? sentryVitePlugin({
          org: '5585aa472c2b',
          project: 'boulderbat-frontend',
          authToken: process.env.SENTRY_AUTH_TOKEN,
          release: { name: process.env.VITE_SENTRY_RELEASE, create: false, finalize: false },
          sourcemaps: { delete: true },
          telemetry: false,
        })
      : false,
  ],
  resolve: {
    alias: { '@': path.resolve(__dirname, './src') },
  },
  server: {
    proxy: {
      '/live': 'http://localhost:8000',
      '/history': 'http://localhost:8000',
      '/prediction': 'http://localhost:8000',
      '/typical-week': 'http://localhost:8000',
      '/docs': 'http://localhost:8000',
      '/redoc': 'http://localhost:8000',
      '/openapi.json': 'http://localhost:8000',
    },
  },
}))
