import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

export default defineConfig(({ mode }) => {
  // 在 Docker 构建时，优先使用环境变量，否则尝试加载父目录的 .env 文件
  let parentEnv = {}
  try {
    parentEnv = loadEnv(mode, path.resolve(process.cwd(), '..'), '')
  } catch (e) {
    console.log('⚠️ 无法加载父目录环境变量，使用默认值')
  }

  // 读取端口配置（优先使用 process.env，然后是 parentEnv，最后是默认值）
  const backendPort = process.env.BACKEND_PORT || parentEnv.BACKEND_PORT || '9050'
  const frontendPort = process.env.FRONTEND_PORT || parentEnv.FRONTEND_PORT || '4080'
  const proxyTarget = `http://127.0.0.1:${backendPort}`

  console.log('🔧 Vite配置信息:')
  console.log(`📡 后端代理目标: ${proxyTarget}`)
  console.log(`🌍 process.env.BACKEND_PORT: ${process.env.BACKEND_PORT}`)
  console.log(`🌍 process.env.FRONTEND_PORT: ${process.env.FRONTEND_PORT}`)
  console.log(`🌍 最终后端端口: ${backendPort}`)
  console.log(`🌍 最终前端端口: ${frontendPort}`)
  console.log(`🌍 当前模式: ${mode}`)

  return {
    plugins: [vue()],
    resolve: {
      alias: {
        '@': path.resolve(__dirname, 'src'),
      },
    },
    define: {
      __VUE_PROD_DEVTOOLS__: false,
      __VUE_PROD_HYDRATION_MISMATCH_DETAILS__: false,
      __VUE_OPTIONS_API__: true,
      __VUE_PROD_DEVTOOLS_GLOBAL_HOOK__: false
    },
    build: {
      outDir: 'dist',
      sourcemap: false,
      rollupOptions: {
        output: {
          chunkFileNames: 'assets/js/[name]-[hash].js',
          entryFileNames: 'assets/js/[name]-[hash].js',
          assetFileNames: 'assets/[ext]/[name]-[hash].[ext]'
        }
      }
    },
    server: {
      port: parseInt(frontendPort),
      host: '0.0.0.0',
      proxy: {
        '/api': {
          target: proxyTarget,
          changeOrigin: true,
          secure: false,
          ws: true,
        },
        '/auto-create-user': {
          target: proxyTarget,
          changeOrigin: true,
          secure: false,
        }
      }
    }
  }
})
