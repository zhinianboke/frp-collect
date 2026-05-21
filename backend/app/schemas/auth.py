"""
认证相关的Pydantic模式
"""
from typing import Optional
from pydantic import BaseModel, EmailStr, validator
from datetime import datetime

from app.models.user import UserRole


class UserBase(BaseModel):
    """用户基础模式"""
    username: str
    email: EmailStr
    role: UserRole = UserRole.USER


class UserCreate(UserBase):
    """用户创建模式"""
    password: str
    
    @validator('username')
    def validate_username(cls, v):
        if not v or len(v) < 3 or len(v) > 20:
            raise ValueError('用户名长度必须在3-20个字符之间')
        return v
    
    @validator('password')
    def validate_password(cls, v):
        if not v or len(v) < 8:
            raise ValueError('密码长度至少8个字符')
        return v


class UserUpdate(BaseModel):
    """用户更新模式"""
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[UserRole] = None
    balance: Optional[float] = None
    status: Optional[str] = None


class UserInDB(UserBase):
    """数据库中的用户模式"""
    id: int
    balance: float
    token: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class UserResponse(UserInDB):
    """用户响应模式"""
    pass


class LoginRequest(BaseModel):
    """登录请求模式"""
    username: str
    password: str
    remember: bool = False


class EmailLoginRequest(BaseModel):
    """邮箱登录请求模式"""
    email: EmailStr
    code: str
    captcha: str


class RegisterRequest(BaseModel):
    """注册请求模式"""
    username: str
    email: EmailStr
    password: str
    confirm_password: str
    captcha_id: str
    captcha: str
    email_code: str
    phone: Optional[str] = None
    is_seller: bool = False
    invitecode: Optional[str] = None

    @validator('confirm_password')
    def passwords_match(cls, v, values):
        if 'password' in values and v != values['password']:
            raise ValueError('两次输入的密码不一致')
        return v


class LoginResponse(BaseModel):
    """登录响应模式"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class ChangePasswordRequest(BaseModel):
    """修改密码请求模式"""
    old_password: str
    new_password: str
    confirm_password: str
    
    @validator('confirm_password')
    def passwords_match(cls, v, values):
        if 'new_password' in values and v != values['new_password']:
            raise ValueError('两次输入的新密码不一致')
        return v


class ResetPasswordRequest(BaseModel):
    """重置密码请求模式"""
    email: EmailStr
    code: str
    new_password: str
    confirm_password: str
    
    @validator('confirm_password')
    def passwords_match(cls, v, values):
        if 'new_password' in values and v != values['new_password']:
            raise ValueError('两次输入的密码不一致')
        return v


class SendEmailCodeRequest(BaseModel):
    """发送邮箱验证码请求模式"""
    email: EmailStr
    captcha_id: str
    captcha: str
    purpose: str = "register"  # 用途：register（注册）或 login（登录）


class CaptchaResponse(BaseModel):
    """验证码响应模式"""
    captcha_id: str
    captcha_image: str


class TokenResponse(BaseModel):
    """Token响应模式"""
    access_token: str
    token_type: str = "bearer"
