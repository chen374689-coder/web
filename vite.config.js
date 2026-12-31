import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

/**
 * 生产构建时将 src/assets/images 同步复制到 dist/images，
 * 保证 /images/*.jpg 路径在 Vercel / Netlify 静态 CDN 环境下可直接访问。
 */
function copyStaticImagesPlugin() {
  return {
    name: 'copy-static-images',
    closeBundle() {
      const rootDir = fileURLToPath(new URL('.', import.meta.url))
      const srcDir = path.join(rootDir, 'src', 'assets', 'images')
      const outDir = path.join(rootDir, 'dist', 'images')
      if (!fs.existsSync(srcDir)) return
      fs.mkdirSync(outDir, { recursive: true })
      fs.cpSync(srcDir, outDir, { recursive: true })
    },
  }
}

// @ 别名让深层组件的 import 更稳定，也方便讲解项目结构。
export default defineConfig({
  plugins: [vue(), copyStaticImagesPlugin()],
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
