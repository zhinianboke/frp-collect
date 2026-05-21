"""
用户相关的Pydantic模式
"""
from typing import Optional, List
from pydantic import BaseModel, EmailStr
from datetime import datetime

from app.models.user import UserRole


class UserListQuery(BaseModel):
    """用户列表查询参数"""
    page: int = 1
    page_size: int = 20
    search: Optional[str] = None
    role: Optional[UserRole] = None
    status: Optional[str] = None


class UserListItem(BaseModel):
    """用户列表项"""
    id: int
    username: str
    email: str
    role: UserRole
    balance: float
    status: str
    created_at: datetime
    last_login_at: Optional[str] = None
    parent_admin_id: Optional[int] = None
    invite_code: Optional[str] = None
    frp_config_count: int = 0  # 套餐总数
    order_count: int = 0  # 订单总数
    
    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    """用户列表响应"""
    items: List[UserListItem]
    total: int
    page: int
    page_size: int
    total_pages: int


class UserDetail(BaseModel):
    """用户详情"""
    id: int
    username: str
    email: str
    role: UserRole
    balance: float
    token: Optional[str] = None
    avatar: Optional[str] = None
    phone: Optional[str] = None
    status: str
    last_login_at: Optional[str] = None
    last_login_ip: Optional[str] = None
    email_verified: int
    created_at: datetime
    updated_at: datetime
    parent_admin_id: Optional[int] = None
    invite_code: Optional[str] = None
    
    class Config:
        from_attributes = True


class UserCreateRequest(BaseModel):
    """创建用户请求"""
    username: str
    email: EmailStr
    password: str
    role: UserRole = UserRole.USER
    balance: float = 0.0
    phone: Optional[str] = None
    parent_admin_id: Optional[int] = None


class UserUpdateRequest(BaseModel):
    """更新用户请求"""
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[UserRole] = None
    balance: Optional[float] = None
    status: Optional[str] = None
    phone: Optional[str] = None
    parent_admin_id: Optional[int] = None


class UserRegisterRequest(BaseModel):
    """用户注册请求"""
    username: str
    email: EmailStr
    password: str
    is_seller: bool = False  # True为卖家(admin)，False为买家(user)
    phone: Optional[str] = None
    invitecode: Optional[str] = None  # 邀请码（买家必填，卖家可选）


class UserBalanceUpdateRequest(BaseModel):
    """用户余额更新请求"""
    amount: float
    description: Optional[str] = None


class UserStatsResponse(BaseModel):
    """用户统计响应"""
    total_users: int
    active_users: int
    admin_users: int
    new_users_today: int
    total_balance: float
