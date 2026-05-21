"""
FRP代理服务器相关的Pydantic模式
"""
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime
from decimal import Decimal


class FrpProxyServerCreate(BaseModel):
    """创建FRP代理服务器"""
    name: str
    server_id: int
    price: Decimal


class FrpProxyServerResponse(BaseModel):
    """FRP代理服务器响应"""
    id: int
    name: str
    owner_id: int
    user_id: int
    server_id: int
    price: Optional[Decimal] = None
    is_listed: Optional[bool] = True
    created_at: datetime
    
    class Config:
        from_attributes = True


class FrpProxyServerListResponse(BaseModel):
    """FRP代理服务器列表响应"""
    items: List[FrpProxyServerResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
