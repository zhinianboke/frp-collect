"""
服务器相关的Pydantic模式
"""
from typing import Optional, List
from pydantic import BaseModel, validator
from datetime import datetime
from decimal import Decimal

from app.models.server import ServerStatus


class ServerBase(BaseModel):
    """服务器基础模式"""
    name: str
    ip: str
    frp_port: int = 7000
    frp_dashboard_port: int = 7500
    frp_dashboard_user: Optional[str] = None
    frp_dashboard_pwd: Optional[str] = None
    port_range: Optional[str] = None
    domain: Optional[str] = None
    upload_bandwidth: Optional[int] = None
    download_bandwidth: Optional[int] = None
    location: Optional[str] = None
    description: Optional[str] = None


class ServerCreate(ServerBase):
    """服务器创建模式"""
    is_proxy: bool = False
    cost_price: Decimal = Decimal('0.00')
    proxy_price: Optional[Decimal] = None
    sale_price: Optional[Decimal] = None

    @validator('ip')
    def validate_ip(cls, v):
        import ipaddress
        try:
            ipaddress.ip_address(v)
        except ValueError:
            raise ValueError('IP地址格式不正确')
        return v

    @validator('frp_port')
    def validate_frp_port(cls, v):
        if not 1 <= v <= 65535:
            raise ValueError('FRP端口号必须在1-65535之间')
        return v

    @validator('frp_dashboard_port')
    def validate_dashboard_port(cls, v):
        if not 1 <= v <= 65535:
            raise ValueError('控制面板端口号必须在1-65535之间')
        return v


class ServerUpdate(BaseModel):
    """服务器更新模式"""
    name: Optional[str] = None
    ip: Optional[str] = None
    frp_port: Optional[int] = None
    frp_dashboard_port: Optional[int] = None
    frp_dashboard_user: Optional[str] = None
    frp_dashboard_pwd: Optional[str] = None
    port_range: Optional[str] = None
    domain: Optional[str] = None
    upload_bandwidth: Optional[int] = None
    download_bandwidth: Optional[int] = None
    status: Optional[ServerStatus] = None
    cost_price: Optional[Decimal] = None
    proxy_price: Optional[Decimal] = None
    sale_price: Optional[Decimal] = None
    location: Optional[str] = None
    description: Optional[str] = None
    expire_date: Optional[datetime] = None
    is_proxy: Optional[bool] = None
    is_listed: Optional[bool] = None


class ServerListItem(BaseModel):
    """服务器列表项"""
    id: int
    name: str
    ip: str
    frp_port: int
    frp_dashboard_port: int
    port_range: Optional[str] = None
    domain: Optional[str] = None
    location: Optional[str] = None
    status: ServerStatus
    is_proxy: bool
    is_listed: bool
    cost_price: Decimal
    sale_price: Optional[Decimal] = None
    upload_bandwidth: Optional[int] = None
    download_bandwidth: Optional[int] = None
    uptime: Optional[Decimal] = None
    response_time: Optional[int] = None
    owner_id: int
    created_at: datetime
    expire_date: Optional[datetime] = None
    stats: Optional[dict] = None
    port_stats: Optional[dict] = None

    # 对接信息字段（仅对普通用户有关联管理员时使用）
    is_proxy_server: Optional[bool] = None
    proxy_name: Optional[str] = None
    proxy_price: Optional[float] = None
    proxy_created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ServerDetail(ServerListItem):
    """服务器详情"""
    frp_dashboard_user: Optional[str] = None
    frp_dashboard_pwd: Optional[str] = None
    description: Optional[str] = None
    last_check_at: Optional[str] = None
    updated_at: datetime


class ServerListQuery(BaseModel):
    """服务器列表查询参数"""
    page: int = 1
    page_size: int = 20
    search: Optional[str] = None
    status: Optional[ServerStatus] = None
    is_proxy: Optional[bool] = None
    owner_id: Optional[int] = None


class ServerListResponse(BaseModel):
    """服务器列表响应"""
    items: List[ServerListItem]
    total: int
    page: int
    page_size: int
    total_pages: int


class ServerStatsResponse(BaseModel):
    """服务器统计响应"""
    total_servers: int
    active_servers: int
    proxy_servers: int
    own_servers: int
    average_uptime: float
    total_bandwidth: int


class ServerMonitorResponse(BaseModel):
    """服务器监控响应"""
    server_id: int
    server_name: str
    status: str
    response_time: Optional[int] = None
    uptime: Optional[Decimal] = None
    last_check_at: Optional[str] = None
    error_message: Optional[str] = None
