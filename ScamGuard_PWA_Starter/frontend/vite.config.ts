import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { VitePWA } from 'vite-plugin-pwa'

export default defineConfig({
  plugins: [
    react(),
    VitePWA({
      registerType: 'autoUpdate',
      includeAssets: ['shield.svg'],
      manifest: {
        name: 'ScamGuard Premium Security',
        short_name: 'ScamGuard',
        description: 'Kiểm tra dấu hiệu lừa đảo trong tin nhắn và đường link',
        theme_color: '#0b1f3a',
        background_color: '#f4f7fb',
        display: 'standalone',
        start_url: '/',
        icons: [
          { src: '/shield.svg', sizes: 'any', type: 'image/svg+xml', purpose: 'any maskable' }
        ]
      }
    })
  ],
  server: { host: '0.0.0.0', port: 5173 }
})
