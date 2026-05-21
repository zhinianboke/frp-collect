"""
API v1 路由汇总
"""
from fastapi import APIRouter

from app.api.v1.endpoints import auth, users, servers, orders, dashboard, profile, frp_configs, frp_config, sources, links, frp_cookies, channels, packages, frp_proxy_servers, datadict, frps_install, xianyu_install, payment_config, payment_channels, payment, client_download, scheduled_tasks, support_config, email_config

api_router = APIRouter()

# 注册各个模块的路由
api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(users.router, prefix="/users", tags=["用户管理"])
api_router.include_router(servers.router, prefix="/servers", tags=["服务器管理"])
api_router.include_router(sources.router, prefix="/sources", tags=["货源管理"])
api_router.include_router(links.router, prefix="/links", tags=["链接管理"])
api_router.include_router(orders.router, prefix="/orders", tags=["订单管理"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["仪表板"])
api_router.include_router(profile.router, prefix="/profile", tags=["个人中心"])
api_router.include_router(frp_configs.router, prefix="/frp", tags=["FRP配置管理"])
api_router.include_router(frp_config.router, prefix="/frp-config", tags=["FRP配置"])
api_router.include_router(frp_config.public_router, prefix="/frp-config", tags=["FRP配置-公开"])
api_router.include_router(channels.router, prefix="/channels", tags=["通道管理"])
api_router.include_router(packages.router, prefix="/user", tags=["用户套餐管理"])
api_router.include_router(frp_cookies.router, prefix="/frp-cookies", tags=["FRP Cookies管理"])
api_router.include_router(frp_proxy_servers.router, prefix="/proxy-servers", tags=["代理服务器管理"])
api_router.include_router(datadict.router, prefix="/datadict", tags=["数据字典管理"])
api_router.include_router(frps_install.router, prefix="/frps-install", tags=["FRPS安装管理"])
api_router.include_router(xianyu_install.router, prefix="/xianyu-install", tags=["闲鱼自动回复安装管理"])
api_router.include_router(payment_config.router, prefix="/payment-config", tags=["支付方式管理"])
api_router.include_router(payment_channels.router, prefix="/payment", tags=["支付渠道管理"])
api_router.include_router(payment.router, prefix="/payment", tags=["支付管理"])
api_router.include_router(client_download.router, prefix="/client", tags=["客户端下载"])
api_router.include_router(scheduled_tasks.router, prefix="/scheduled-tasks", tags=["定时任务管理"])
api_router.include_router(support_config.admin_router, prefix="/admin/support-config", tags=["售后服务配置-管理员"])
api_router.include_router(support_config.public_router, prefix="/support-config", tags=["售后服务配置-公开"])
api_router.include_router(email_config.router, prefix="/email-config", tags=["邮箱配置管理"])
