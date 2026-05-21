# FRP 代理服务管理系统

<div align="center">

![Version](https://img.shields.io/badge/version-2.0.0-green?style=flat-square)
![License](https://img.shields.io/badge/license-AGPL--3.0-red?style=flat-square)
![Vue](https://img.shields.io/badge/Vue-3.3-brightgreen?style=flat-square)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square)

基于 **Vue3 + FastAPI** 的 FRP 内网穿透代理服务管理平台

</div>

---

## 项目简介

FRP-Collect 是一个完整的 FRP（Fast Reverse Proxy）内网穿透代理服务商业化管理系统。它将 FRP 服务器资源以套餐形式出售给用户，用户购买后系统自动生成客户端配置文件，实现内网设备的公网访问。

适用于：
- 个人或团队搭建内网穿透服务平台
- 将闲置服务器带宽资源变现
- 为 NAS、监控、开发环境等提供远程访问服务
- 学习 Vue3 + FastAPI 全栈项目架构

核心流程：**管理员添加服务器 → 配置套餐和价格 → 用户注册购买 → 系统自动生成 FRP 配置 → 用户下载客户端连接使用**

---

## 功能概览

**用户体系** — 三级权限（超级管理员 / 管理员 / 普通用户），支持管理员邀请码、用户归属关系

**服务器管理** — 服务器 CRUD、带宽配置、端口范围、状态监控、到期管理、远程 FRPS 安装

**套餐与订单** — FRP 配置套餐管理、完整订单生命周期（待支付→已支付→已开通→已到期）、续费支持

**支付系统** — 支付宝、微信支付、码支付、余额支付，支付渠道可在管理后台动态配置

**FRP 配置** — 自动生成 frpc.toml 配置文件，支持 TCP/UDP/HTTP/HTTPS 协议，多平台客户端下载

**系统功能** — 邮件验证、定时任务（自动续费检查/状态巡检）、数据统计仪表板、ECharts 可视化

---

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + Element Plus + Pinia + Vue Router + ECharts + Vite |
| 后端 | FastAPI + SQLAlchemy 2.0 + Pydantic 2 + APScheduler |
| 数据库 | MySQL 8.0 + Redis 7 |
| 部署 | Docker Compose（4 容器：MySQL + Redis + 后端 + 前端） |

---

## 快速开始

### 环境要求

- Docker 20.10+
- Docker Compose 2.0+
- 内存 2GB+

### 一键部署

```bash
# 1. 克隆项目
git clone https://github.com/your-username/frp-collect.git
cd frp-collect

# 2. 复制环境变量配置
cp .env.example .env

# 3. 启动所有服务
docker compose up -d --build

# 4. 等待服务启动完成（首次约 2-3 分钟）
docker compose ps
```

### 访问系统

| 服务 | 地址 |
|------|------|
| 前端界面 | http://localhost:4080 |
| 后端 API | http://localhost:9050/api |
| API 文档 | http://localhost:9050/docs |

### 默认账户

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 超级管理员 | admin | admin123 |
| 管理员 | admin1 | admin123 |
| 普通用户 | user1 | user123 |

> ⚠️ 首次登录后请立即修改默认密码

---

## 项目结构

```
frp-collect/
├── frontend/                # Vue3 前端
│   ├── src/
│   │   ├── views/          # 页面（admin/user/auth/dashboard）
│   │   ├── api/            # API 接口封装
│   │   ├── stores/         # Pinia 状态管理
│   │   ├── router/         # 路由配置
│   │   └── components/     # 公共组件
│   ├── Dockerfile
│   └── package.json
├── backend/                 # FastAPI 后端
│   ├── app/
│   │   ├── api/v1/endpoints/  # API 端点（25+ 模块）
│   │   ├── models/         # SQLAlchemy 数据模型
│   │   ├── schemas/        # Pydantic 请求/响应模型
│   │   ├── services/       # 业务逻辑层
│   │   ├── core/           # 配置、数据库连接
│   │   └── utils/          # 工具函数
│   ├── migrations/         # 数据库迁移
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── docker/                  # Nginx 配置
├── docker-compose.yml       # Docker 编排（开箱即用）
├── .env.example             # 环境变量模板
└── README.md
```

---

## 系统截图

### 服务器管理

浏览可用服务器，支持购买或免费试用：

![服务器管理](docs/images/fuwuq.png)

### 套餐管理

管理已购买的服务器套餐，配置端口映射：

![套餐管理](docs/images/taocanguanli.png)

### 添加通道

配置内网端口映射，系统自动分配公网端口：

![添加通道](docs/images/tianjiatongdao.png)

### 获取配置文件

自动生成 frpc.toml 配置，一键复制即可使用：

![配置文件](docs/images/peizhiwenjian.png)

### 客户端下载

支持 Windows、Linux、macOS、Android 多平台客户端：

![客户端下载](docs/images/kehuduan.png)

### Windows 客户端运行

双击启动，连接成功即可使用：

![Windows启动](docs/images/windows-qidong.png)

![连接成功](docs/images/windows-chenggong.png)

---

## 使用流程

1. **选择服务器** — 在服务器管理页面浏览并购买/试用
2. **添加通道** — 在套餐管理中配置需要映射的内网端口
3. **获取配置** — 系统自动生成 frpc.toml 配置文件
4. **下载客户端** — 根据操作系统下载对应的 FRP 客户端
5. **启动连接** — 运行客户端，内网设备即可通过公网访问

系统内置了详细的使用教程（Windows / Linux / Android / 群辉NAS / 飞牛NAS / Docker），用户登录后可在教程页面查看。

---

## 环境变量说明

复制 `.env.example` 为 `.env`，主要配置项：

```bash
# 端口
FRONTEND_PORT=4080
BACKEND_PORT=9050

# 数据库（默认使用内置 MySQL 容器）
DB_HOST=mysql              # 容器名，内置数据库
DB_PASSWORD=frp_password_123456

# Redis（默认使用内置 Redis 容器）
REDIS_HOST=redis           # 容器名，内置 Redis
REDIS_PASSWORD=frp_redis_123456

# JWT 密钥（生产环境务必修改）
JWT_SECRET=your-super-secret-jwt-key-256-bits-long-change-in-production
```

**使用远程数据库**：将 `DB_HOST` / `REDIS_HOST` 改为远程 IP，并注释掉 `docker-compose.yml` 中的 mysql 和 redis 服务即可。

---

## 本地开发

### 后端

```bash
cd backend
python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

---

## API 模块

系统包含 25+ API 模块：

认证、用户管理、服务器管理、订单管理、套餐管理、支付管理、FRP 配置、通道管理、代理服务器、仪表板统计、个人中心、客户端下载、定时任务、邮箱配置、售后服务配置、数据字典、FRPS 远程安装等。

完整 API 文档启动后访问：http://localhost:9050/docs

---

## 生产部署建议

- 修改所有默认密码（数据库、Redis、JWT、管理员账户）
- 配置 SSL 证书，启用 HTTPS
- 设置防火墙，只开放 80/443 端口
- 配置定时数据库备份
- 在管理后台配置邮件服务和支付渠道

---

## 许可证

本项目采用 [AGPL-3.0](LICENSE) 协议开源。

**⚠️ 商业使用声明：本项目禁止任何形式的商业用途。** 包括但不限于：
- 将本系统或其衍生版本用于商业运营、收费服务
- 将本系统集成到商业产品中
- 基于本系统提供付费的 SaaS 服务

如有商业使用需求，请联系作者获取商业授权。

个人学习、研究、非营利性使用不受限制。

---

## 免责声明

本系统仅供学习和研究使用，请遵守相关法律法规。生产环境使用时请确保系统安全配置到位。
