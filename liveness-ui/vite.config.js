import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({

  plugins: [
    react()
  ],

  // React application URL:
  // https://vikasjagtap.tech/liveverify/

  base: '/liveverify/',

  server: {

    host: '0.0.0.0',

    port: 5173,

    allowedHosts: [
      'vikasjagtap.tech',
      'visionai.vikasjagtap.tech'
    ]
  }

})
