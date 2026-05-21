from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel


class ChannelBase(BaseModel):
    name: str
    local_ip: str = "127.0.0.1"
    local_port: int
    remote_port: Optional[int] = None
    protocol: str
    package_code: str
    server_id: int


class ChannelCreate(BaseModel):
    name: str
    local_ip: str = "127.0.0.1"
    local_port: int
    remote_port: Optional[int] = None
    protocol: str
    package_code: str
    server_id: int


class ChannelUpdate(BaseModel):
    name: Optional[str] = None
    local_ip: Optional[str] = None
    local_port: Optional[int] = None
    remote_port: Optional[int] = None
    protocol: Optional[str] = None


class ChannelData(BaseModel):
    """通道数据"""
    id: int
    name: str
    local_ip: str
    local_port: int
    remote_port: int
    protocol: str
    package_code: str
    server_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ChannelResponse(BaseModel):
    """通道创建/更新响应（统一格式）"""
    success: bool
    message: Optional[str] = None
    data: Optional[ChannelData] = None


class ChannelListResponse(BaseModel):
    items: List[ChannelData]
    total: int
