# 多阶段构建 - 基础镜像
FROM node:18-alpine as base

# 设置构建参数
ARG BUILD_ENV=production
ARG API_BASE_URL=http://localhost:8000/api

# 设置环境变量
ENV NODE_ENV=${BUILD_ENV} \
    VITE_API_BASE_URL=${API_BASE_URL}

# 安装系统依赖
RUN apk add --no-cache \
    git \
    python3 \
    make \
    g++

# 创建非root用户
RUN addgroup -g 1001 -S nodejs && \
    adduser -S nextjs -u 1001

# 设置工作目录
WORKDIR /app

# 复制package文件
COPY package*.json ./

# 开发阶段
FROM base as development

# 安装所有依赖（包括开发依赖）
RUN npm ci

# 复制源代码
COPY . .

# 设置权限
RUN chown -R nextjs:nodejs /app
USER nextjs

# 暴露端口
EXPOSE 3000

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD wget --no-verbose --tries=1 --spider http://localhost:3000 || exit 1

# 启动开发服务器
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]

# 构建阶段
FROM node:18-alpine as build-stage

# 设置构建参数
ARG BUILD_ENV=production
ARG API_BASE_URL=http://localhost:9050/api
ARG BACKEND_PORT=9050
ARG FRONTEND_PORT=4080

# 设置环境变量
ENV NODE_ENV=${BUILD_ENV} \
    VITE_API_BASE_URL=${API_BASE_URL} \
    BACKEND_PORT=${BACKEND_PORT} \
    FRONTEND_PORT=${FRONTEND_PORT}

# 安装系统依赖
RUN apk add --no-cache git python3 make g++

# 设置工作目录
WORKDIR /app

# 复制 package 文件（包含 lockfile，确保与本地一致）
COPY package*.json ./

# 使用锁定版本安装依赖（包括开发依赖）
RUN npm ci --include=dev

# 复制源代码
COPY . .

# 构建应用
RUN npm run build

# 生产阶段
FROM nginx:alpine as production

# 安装必要工具
RUN apk add --no-cache curl

# 创建nginx用户
RUN addgroup -g 101 -S nginx || true && \
    adduser -S -D -H -u 101 -h /var/cache/nginx -s /sbin/nologin -G nginx -g nginx nginx || true

# 复制构建结果到nginx目录
COPY --from=build-stage /app/dist /usr/share/nginx/html

# 复制nginx配置
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 创建nginx日志目录
RUN mkdir -p /var/log/nginx && \
    chown -R nginx:nginx /var/log/nginx && \
    chown -R nginx:nginx /var/cache/nginx && \
    chown -R nginx:nginx /usr/share/nginx/html

# 创建健康检查页面
RUN echo '<!DOCTYPE html><html><head><title>Health Check</title></head><body><h1>OK</h1></body></html>' > /usr/share/nginx/html/health

# 暴露端口
EXPOSE 80

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:80/health || exit 1

# 启动nginx
CMD ["nginx", "-g", "daemon off;"]

# 默认使用生产阶段
# FROM ${BUILD_ENV:-production} as final
