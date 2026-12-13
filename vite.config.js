import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// @ 别名让深层组件的 import 更稳定，也方便讲解项目结构。
export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  build: {
    chunkSizeWarningLimit: 900,
  },
  server: {
    // 允许通过临时隧道访问，便于课堂展示。
    allowedHosts: true,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/images': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
    watch: {
      // 测试脚本与截图目录会被频繁写入，排除它们避免开发服务器重复重启。
      ignored: [
        '**/scripts/**',
        '**/test-shots/**',
        '**/docs/**',
        '**/*.md',
        '**/server/data/**',
        '**/.*.tmpdir/**',
        '**/*.tmp',
      ],
    },
  },
  preview: {
    allowedHosts: true,
  },
})
